"""One disconnected, ephemeral PyTorch process per approved private generation."""
import asyncio
import contextlib
import media_codec
import io
import json
import os
from pathlib import Path
import resource
import signal
import re
import socket
import sys
import tempfile
import wave

from admission import admit_cuda
from provenance import NAME, MAX_MODEL, approved_model, bounded_text, digest, object_pairs, read_manifest

SOCKET=Path("/run/thinkframe/neural/generator.sock")
LIMIT=524288


def approved_pipeline(root,manifest_path,expected,family):
    manifest=read_manifest(manifest_path,expected)
    if set(manifest)!={"model_id","revision","license","license_review","artifacts"} or not all(
            bounded_text(manifest[k]) for k in ("model_id","revision","license","license_review")):
        raise ValueError()
    entries=manifest["artifacts"]
    if root.is_symlink() or not root.is_dir() or not isinstance(entries,dict) or not 1<=len(entries)<=128:
        raise ValueError()
    remaining=MAX_MODEL
    seen=set()
    for path in root.rglob("*"):
        rel=path.relative_to(root)
        if path.is_symlink() or len(rel.parts)>2 or not all(NAME.fullmatch(p) for p in rel.parts):
            raise ValueError()
        if path.is_dir():
            continue
        if path.suffix not in (".json",".txt",".safetensors",".model",".md"):
            raise ValueError()
        actual,size=digest(path,remaining)
        if entries.get(str(rel))!=actual:
            raise ValueError()
        remaining-=size
        seen.add(str(rel))
    if seen!=set(entries) or "model_index.json" not in entries:
        raise ValueError()
    index=json.loads((root/"model_index.json").read_text(),object_pairs_hook=object_pairs)
    expected_class="StableDiffusionPipeline" if family in ("stable-diffusion","stable-edit") else "TextToVideoSDPipeline"
    if index.get("_class_name")!=expected_class:
        raise ValueError()
    components=["unet","vae","text_encoder"]
    if family in ("stable-diffusion","stable-edit"):
        components.append("safety_checker")
    if not all(any(n.startswith(k+"/") and n.endswith(".safetensors") for n in seen) for k in components):
        raise ValueError()
    return manifest


def synthesize(torch,root,family,device,prompt):
    from transformers import AutoTokenizer, MusicgenForConditionalGeneration, VitsModel
    tokenizer=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False)
    tokens=tokenizer(prompt,return_tensors="pt",truncation=False)
    if tokens.input_ids.shape[-1]>160:
        raise ValueError()
    inputs={k:v.to(device) for k,v in tokens.items() if k in ("input_ids","attention_mask")}
    cls=VitsModel if family=="vits" else MusicgenForConditionalGeneration
    model=cls.from_pretrained(root,local_files_only=True,use_safetensors=True).eval().to(device)
    if family=="vits":
        audio=model(**inputs).waveform[0]
        rate=model.config.sampling_rate
    else:
        audio=model.generate(**inputs,max_new_tokens=100,do_sample=True)[0].mean(dim=0)
        rate=model.config.audio_encoder.sampling_rate
    if (not 8000<=rate<=48000 or audio.ndim!=1 or not 1<=audio.numel()<=min(rate*8,260000)
            or not torch.isfinite(audio).all()):
        raise ValueError()
    pcm=(audio.detach().float().cpu().clamp(-1,1)*32767).round().numpy().astype("<i2").tobytes()
    buf=io.BytesIO()
    with wave.open(buf,"wb") as writer:
        writer.setnchannels(1)
        writer.setframerate(rate)
        writer.setsampwidth(2)
        writer.writeframes(pcm)
    return buf.getvalue()


def render(torch,root,family,device,prompt,seed,source):
    from diffusers import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline, TextToVideoSDPipeline
    cls=StableDiffusionPipeline if family in ("stable-diffusion","stable-edit") else TextToVideoSDPipeline
    pipeline=cls.from_pretrained(str(root),local_files_only=True,use_safetensors=True,
        torch_dtype=torch.float16 if device=="cuda" else torch.float32).to(device)
    pipeline.set_progress_bar_config(disable=True)
    if len(pipeline.tokenizer(prompt,truncation=False).input_ids)>pipeline.text_encoder.config.max_position_embeddings:
        raise ValueError()
    generator=torch.Generator(device=device).manual_seed(seed)
    if family in ("stable-diffusion","stable-edit"):
        if pipeline.safety_checker is None:
            raise ValueError()
        if family=="stable-edit":
            from PIL import ImageOps
            image=media_codec.still(source["mime"],media_codec.source_bytes(source))
            pipeline=StableDiffusionImg2ImgPipeline(**pipeline.components)
            result=pipeline(prompt=prompt,image=ImageOps.fit(image,(320,320)),strength=0.55,
                            num_inference_steps=20,generator=generator)
        else:
            result=pipeline(prompt=prompt,width=320,height=320,num_inference_steps=20,generator=generator)
        if result.nsfw_content_detected!=[False] or result.images[0].size!=(320,320):
            raise ValueError()
        buf=io.BytesIO()
        result.images[0].convert("RGB").save(buf,format="PNG")
        return buf.getvalue()
    frames=pipeline(prompt=prompt,width=192,height=192,num_frames=8,num_inference_steps=16,
                    generator=generator,output_type="pil").frames[0]
    if len(frames)!=8 or any(frame.size!=(192,192) for frame in frames):
        raise ValueError()
    return write_video(frames,4)


def write_video(frames,fps):
    import imageio_ffmpeg
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/"clip.mp4"
        encoder=imageio_ffmpeg.write_frames(str(target),(192,192),fps=fps,codec="libx264",
                   pix_fmt_in="rgb24",pix_fmt_out="yuv420p",output_params=["-threads","1","-an"])
        with contextlib.closing(encoder):
            next(encoder)
            for frame in frames:
                encoder.send(frame.convert("RGB").tobytes())
        with target.open("rb") as stream:
            data=stream.read(LIMIT+1)
        if data[4:8]!=b"ftyp" or b"moov" not in data:
            raise ValueError()
        return data


def visual_frames(mime,raw):
    from PIL import Image
    if mime in ("video/mp4","video/quicktime","video/webm","video/x-matroska"):
        if mime in ("video/mp4","video/quicktime") and raw[4:8]!=b"ftyp":
            raise ValueError()
        if mime in ("video/webm","video/x-matroska") and not raw.startswith(b"\x1aE\xdf\xa3"):
            raise ValueError()
        filters=("trim=start=0:duration=6,setpts=PTS-STARTPTS,fps=1:start_time=0:round=up,"
                 "scale=384:384:force_original_aspect_ratio=decrease,"
                 "pad=384:384:(ow-iw)/2:(oh-ih)/2")
        frames=media_codec.decode(raw,mime,True,filters)
        size=384*384*3
        if not size<=len(frames)<=6*size or len(frames)%size:
            raise ValueError()
        for offset in range(0,len(frames),size):
            yield Image.frombytes("RGB",(384,384),frames[offset:offset+size])
    else:
        fmt={"image/png":"PNG","image/jpeg":"JPEG","image/bmp":"BMP","image/webp":"WEBP"}[mime]
        with Image.open(io.BytesIO(raw),formats=[fmt]) as source:
            if source.width*source.height>4194304 or getattr(source,"n_frames",1)!=1:
                raise ValueError()
            yield source.convert("RGB")


def _socket_read(sock,size):
    data=bytearray()
    while len(data)<size:
        chunk=sock.recv(size-len(data))
        if not chunk:
            raise ValueError("Speech service closed")
        data.extend(chunk)
    return bytes(data)


def speech_status():
    try:
        with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as client:
            client.settimeout(2)
            client.connect("/run/thinkframe/speech/recognizer.sock")
            client.sendall(b"STATUS".ljust(64,b"\0")+bytes(4))
            marker=_socket_read(client,4)
            if marker!=b"\xff\xff\xff\xff":
                return None
            length=int.from_bytes(_socket_read(client,4),"big")
            if not 1<=length<=1024:
                return None
            value=json.loads(_socket_read(client,length))
            if (not isinstance(value,dict) or set(value)!={"model","revision","digest","device","workspace"}
                    or not re.fullmatch(r"[a-f0-9]{64}",value["digest"])
                    or value["device"] not in ("cpu","cuda")):
                return None
            return value
    except (OSError,ValueError,TimeoutError,UnicodeError,RecursionError,TypeError):
        return None


def transcribe_video(route,source):
    import base64
    import hashlib
    raw=base64.b64decode(source["data"],validate=True)
    if (not 44<=len(raw)<=4194304 or hashlib.sha256(raw).hexdigest()!=source["sha256"]
            or not re.fullmatch("[a-f0-9]{64}",source["token"])):
        raise ValueError()
    expected=(route["speech_model"],route["speech_revision"],route["speech_digest"],route["speech_device"],route["workspace"])
    status=speech_status()
    if status is None or (status["model"],status["revision"],status["digest"],status["device"],status["workspace"])!=expected:
        raise ValueError()
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as client:
        client.settimeout(90)
        client.connect("/run/thinkframe/speech/recognizer.sock")
        client.sendall(route["speech_digest"].encode("ascii")+len(raw).to_bytes(4,"big")+raw)
        size=int.from_bytes(_socket_read(client,4),"big")
        if size==0:
            return None
        if not 1<=size<=4096:
            raise ValueError()
        result=_socket_read(client,size).decode("utf-8")
    result=" ".join(result.split())
    if not bounded_text(result,4096):
        raise ValueError()
    return result


def understand(root,device,question,source,captions=None,transcript=None,speech_digest=None):
    import base64
    import hashlib
    from transformers import BlipForQuestionAnswering, BlipProcessor
    raw=base64.b64decode(source["data"],validate=True)
    if (not 44<=len(raw)<=4194304 or hashlib.sha256(raw).hexdigest()!=source["sha256"]
            or not re.fullmatch("[a-f0-9]{64}",source["token"])):
        raise ValueError()
    processor=BlipProcessor.from_pretrained(root,local_files_only=True)
    model=BlipForQuestionAnswering.from_pretrained(root,local_files_only=True,use_safetensors=True).eval().to(device)
    lines=["Source "+source["token"],"SHA-256 "+source["sha256"],"Question "+question]
    frame_answers=[]
    for index,frame in enumerate(visual_frames(source["mime"],raw)):
        batch=processor(images=frame,text=question,return_tensors="pt")
        if batch.input_ids.shape[-1]>128:
            raise ValueError()
        ids=model.generate(pixel_values=batch.pixel_values.to(device),input_ids=batch.input_ids.to(device),
                           attention_mask=batch.attention_mask.to(device),max_new_tokens=40,do_sample=False)
        answer=" ".join(processor.decode(ids[0],skip_special_tokens=True).split())
        if not bounded_text(answer,384):
            raise ValueError()
        label=f"Sample {index+1} (relative sampling grid {index}s)" if source["mime"].startswith("video/") else "Image"
        lines.append(label+" · "+answer)
        frame_answers.append(answer)
    if source["mime"].startswith("video/") and frame_answers:
        lines.append("Sampled visual evidence summary (not continuous video analysis): "+" ".join(frame_answers))
    if len(lines)==3:
        raise ValueError()
    if transcript is not None:
        lines.extend(["Audio transcript (local speech model "+str(speech_digest)+"):",transcript])
    elif speech_digest is not None:
        lines.append("Audio: no decodable audio stream in the bounded source.")
    if captions is not None:
        caption_text=media_codec.parse_subtitles(captions)
        lines.extend(["Sidecar captions "+captions["token"]+" · SHA-256 "+captions["sha256"],caption_text])
    result="\n".join(lines).encode("utf-8")
    if len(result)>8192:
        raise ValueError()
    return result


def compute():
    resource.setrlimit(resource.RLIMIT_FSIZE,(LIMIT,LIMIT))
    resource.setrlimit(resource.RLIMIT_CPU,(420,440))
    payload=json.loads(sys.stdin.buffer.read(5700001),object_pairs_hook=object_pairs)
    if not isinstance(payload,dict) or not {"route","seed","prompt"}<=set(payload) or set(payload)-{"route","seed","prompt","vision","captions"}:
        raise ValueError()
    route,seed,prompt=payload["route"],payload["seed"],payload["prompt"]
    if "captions" in payload and route["family"]!="video-understanding":
        raise ValueError()
    path=Path("/run/thinkframe/neural.json")
    expected=os.environ["THINKFRAME_NEURAL_REGISTRY_SHA256"]
    if (digest(path,32768)[0]!=expected or route not in json.loads(path.read_bytes(),object_pairs_hook=object_pairs)
            or type(seed) is not int or not 0<=seed<=2147483647 or not bounded_text(prompt,512)
            or len(prompt.encode())>512):
        raise ValueError()
    identity=route["device"]
    if identity!=os.getenv("THINKFRAME_GPU_UUID","cpu"):
        raise ValueError()
    device="cpu" if identity=="cpu" else "cuda"
    memory=route["memory_mib"]
    if type(memory) is not int or not 512<=memory<=32768:
        raise ValueError()
    if device=="cpu":
        bound=memory*1024**2
        resource.setrlimit(resource.RLIMIT_AS,(bound,bound))
    family=route["family"]
    model=route["digest"]
    if len(model)!=64 or any(c not in "0123456789abcdef" for c in model):
        raise ValueError()
    if family in media_codec.FAMILIES:
        if not media_codec.mounted(route) or seed!=0:
            raise ValueError()
        data=media_codec.transform(family,prompt,payload["vision"],write_video)
        if not 44<=len(data)<=LIMIT:
            raise ValueError()
        sys.stdout.buffer.write(data)
        return
    root=Path("/models")/model
    manifest=Path("/manifests")/(model+".json")
    if family in ("vits","musicgen","blip-vqa","video-understanding"):
        proof=approved_model(root,manifest,model)
    elif family in ("stable-diffusion","stable-edit","text-to-video"):
        proof=approved_pipeline(root,manifest,model,family)
    else:
        raise ValueError()
    if (proof["model_id"],proof["revision"])!=(route["model"],route["revision"]):
        raise ValueError()
    import torch
    torch.set_num_threads(2)
    if device=="cuda":
        try:
            admit_cuda(torch,memory,maximum_mib=min(32768,int(os.getenv("THINKFRAME_NEURAL_GPU_MAX_MIB","32768"))),headroom_mib=512,require_lock=True)
        except RuntimeError:
            sys.exit(75)
    torch.manual_seed(seed)
    with torch.inference_mode():
        if family=="blip-vqa":
            data=understand(root,device,prompt,payload["vision"])
        elif family=="video-understanding":
            transcript=transcribe_video(route,payload["vision"])
            data=understand(root,device,prompt,payload["vision"],payload.get("captions"),transcript,route["speech_digest"])
        elif family in ("vits","musicgen"):
            data=synthesize(torch,root,family,device,prompt)
        else:
            data=render(torch,root,family,device,prompt,seed,payload.get("vision"))
    if not 44<=len(data)<=LIMIT:
        raise ValueError()
    sys.stdout.buffer.write(data)


async def serve():
    slot=asyncio.Lock()
    async def request(reader,writer):
        proc=None
        tasks=[]
        try:
            async with asyncio.timeout(5):
                length=int.from_bytes(await reader.readexactly(4),"big")
                if length==0:
                    path=Path("/run/thinkframe/neural.json")
                    checksum=digest(path,32768)[0]
                    if checksum!=os.environ["THINKFRAME_NEURAL_REGISTRY_SHA256"]:
                        return
                    device=os.getenv("THINKFRAME_GPU_UUID","cpu")
                    speech=await asyncio.to_thread(speech_status)
                    mounted=[]
                    for item in json.loads(path.read_bytes(),object_pairs_hook=object_pairs):
                        key=item["digest"]
                        if item["family"] in media_codec.FAMILIES:
                            if device=="cpu" and media_codec.mounted(item):
                                mounted.append(key)
                            continue
                        if item["family"]=="video-understanding" and (
                                speech is None or (speech["model"],speech["revision"],speech["digest"],speech["device"],speech["workspace"]) !=
                                (item.get("speech_model"),item.get("speech_revision"),item.get("speech_digest"),item.get("speech_device"),item.get("workspace"))):
                            continue
                        if (item["device"]==device and (device=="cpu" or
                                item["memory_mib"]<=int(os.getenv("THINKFRAME_NEURAL_GPU_MAX_MIB","32768")))
                            and len(key)==64 and all(c in "0123456789abcdef" for c in key)
                            and (Path("/models")/key).is_dir()
                            and (Path("/manifests")/(key+".json")).is_file()):
                            mounted.append(key)
                    writer.write(json.dumps(dict(registry=checksum,device=device,mounted=mounted,speech=speech)).encode()+b"\n")
                    await writer.drain()
                    return
                if not 1<=length<=5700000:
                    return
                raw=await reader.readexactly(length)
            if slot.locked():
                writer.write((1).to_bytes(4,"big"))
                await writer.drain()
                return
            async with slot:
                proc=await asyncio.create_subprocess_exec(sys.executable,__file__,"compute",start_new_session=True,
                    stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
                child=asyncio.create_task(proc.communicate(raw))
                closed=asyncio.create_task(reader.read(1))
                tasks=[child,closed]
                done,_=await asyncio.wait(tasks,timeout=230,return_when=asyncio.FIRST_COMPLETED)
                if closed in done or child not in done:
                    return
                output=child.result()[0]
                if proc.returncode!=0 or not 44<=len(output)<=LIMIT:
                    output=b"x" if proc.returncode==75 else b""
                writer.write(len(output).to_bytes(4,"big")+output)
                await writer.drain()
        except (OSError,TimeoutError,asyncio.IncompleteReadError):
            pass
        finally:
            if proc and proc.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(proc.pid,signal.SIGKILL)
                await proc.wait()
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks,return_exceptions=True)
            writer.close()
    os.umask(0o077)
    if SOCKET.is_socket():
        SOCKET.unlink()
    server=await asyncio.start_unix_server(request,str(SOCKET),backlog=2,limit=4096)
    async with server:
        await server.serve_forever()


if __name__=="__main__":
    if sys.argv[1:]==["compute"]:
        compute()
    else:
        asyncio.run(serve())

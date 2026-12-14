"""Isolated, serial, offline speech recognition. No database or network access."""
import io
import json
import os
import re
from pathlib import Path
import socket
import stat
import subprocess
import wave

from provenance import approved_model

SOCKET = Path("/run/thinkframe/speech/recognizer.sock")
LIMIT = 4 * 1024 * 1024
STATUS = b"STATUS".ljust(64,b"\0")
TIMED = 1<<31
CAPTION_LIMIT = 16384


class NoAudioError(ValueError):
    pass


def compressed_pcm(raw,timing=None):
    import imageio_ffmpeg
    if raw[:4]==b"fLaC":
        mux="flac"
    elif raw[:4]==b"OggS":
        mux="ogg"
    elif raw[:3]==b"ID3" or (len(raw)>2 and raw[0]==0xff and raw[1]&0xe0==0xe0):
        mux="mp3"
    elif raw[4:8]==b"ftyp":
        mux="mov"
    elif raw[:4]==b"\x1aE\xdf\xa3":
        mux="matroska"
    else:
        raise ValueError("Unsupported media container")
    command=[imageio_ffmpeg.get_ffmpeg_exe(),"-hide_banner","-nostats","-v","info" if timing is not None else "error","-nostdin","-protocol_whitelist","pipe",
             "-threads","1","-filter_threads","1","-max_pixels","4194304","-f",mux]
    if mux=="mov":
        command.extend(["-enable_drefs","0"])
    if timing is not None:
        command.append("-copyts")
    command.extend(["-i","pipe:0","-map","0:a:0?","-vn","-sn","-dn","-map_metadata","-1"])
    if timing is not None:
        command.extend(["-af","aformat=sample_fmts=s16:sample_rates=16000:channel_layouts=mono,atrim=duration=20,asettb=1/16000,ashowinfo"])
    command.extend(["-t","20","-ac","1","-ar","16000","-f","s16le","pipe:1"])
    try:
        result=subprocess.run(command,input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              check=True,timeout=20)
    except subprocess.CalledProcessError as error:
        detail=error.stderr[-2048:].lower() if error.stderr else b""
        if b"does not contain any stream" in detail or b"matches no streams" in detail:
            raise NoAudioError("No audio stream") from None
        raise ValueError("Media decode failed") from None
    pcm=result.stdout
    if not pcm:
        raise NoAudioError("No audio stream")
    count=len(pcm)//2
    check_pcm(count,16000,1,2)
    if len(pcm)!=count*2:
        raise ValueError("Incomplete decoded audio")
    if timing is not None and len(result.stderr)<=262144:
        # ashowinfo reports the actual resampled PCM frame timestamps in the
        # explicit 1/16000 time base. Discontinuities or trimmed output make
        # cross-stream alignment unavailable, never an invented origin.
        log=result.stderr.decode("utf-8",errors="replace")
        rows=re.findall(r"\[Parsed_ashowinfo_[^\]]+\]\s+n:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:[^\r\n]*?rate:16000\s+nb_samples:(\d+)",log)
        total=0;first=None;valid=bool(rows)
        for i,(index,pts,samples) in enumerate(rows):
            pts,samples=int(pts),int(samples)
            if first is None:
                first=pts
            if (int(index)!=i or pts!=first+total or samples<=0 or samples>count):
                valid=False;break
            total+=samples
        if valid and total==count and abs(first)<=86400*16000:
            # Millisecond rounding is explicitly limited to +/-1ms.
            timing["timeline_start_ms"]=round(first*1000/16000)
    return bytearray(pcm)


def pcm_frames(raw,timing=None):
    """Read bounded PCM or decode supported offline audio/video containers."""
    if not 44 <= len(raw) <= LIMIT:
        raise ValueError("Audio size")
    if raw[:4] == b"RIFF" and raw[8:12] == b"WAVE":
        if int.from_bytes(raw[4:8],"little")+8 != len(raw):
            raise ValueError("WAV length")
        with wave.open(io.BytesIO(raw), "rb") as wav:
            count, rate, channels = wav.getnframes(), wav.getframerate(), wav.getnchannels()
            width = wav.getsampwidth()
            if wav.getcomptype() != "NONE":
                raise ValueError("Unsupported recording")
            check_pcm(count, rate, channels, width)
            samples = bytearray(wav.readframes(count))
        little = True
    elif raw[:4] == b"FORM" and raw[8:12] == b"AIFF":
        if int.from_bytes(raw[4:8],"big")+8 != len(raw):
            raise ValueError("AIFF length")
        offset, chunks, common, samples = 12, 0, None, None
        while offset < len(raw):
            chunks += 1
            if chunks > 256 or offset+8 > len(raw):
                raise ValueError("Invalid chunk")
            tag = raw[offset:offset+4]
            size = int.from_bytes(raw[offset+4:offset+8],"big")
            start = offset+8
            end = start+size
            if end+(size&1) > len(raw):
                raise ValueError("Truncated chunk")
            if tag == b"COMM":
                if common is not None or size != 18:
                    raise ValueError("Invalid common chunk")
                channels = int.from_bytes(raw[start:start+2],"big")
                count = int.from_bytes(raw[start+2:start+6],"big")
                bits = int.from_bytes(raw[start+6:start+8],"big")
                if bits not in (8,16,24,32):
                    raise ValueError("Unsupported sample width")
                width = bits//8
                exponent = int.from_bytes(raw[start+8:start+10],"big")
                mantissa = int.from_bytes(raw[start+10:end],"big")
                # Positive, normalized 80-bit extended integer sample rate.
                if not 0x400B <= exponent <= 0x400E or mantissa < 1<<63:
                    raise ValueError("Invalid sample rate")
                shift = 63-(exponent-16383)
                rate, fraction = divmod(mantissa,1<<shift)
                if fraction:
                    raise ValueError("Noninteger sample rate")
                check_pcm(count, rate, channels, width)
                common = (count,rate,channels,width)
            elif tag == b"SSND":
                if samples is not None or size < 8 or raw[start:start+8] != bytes(8):
                    raise ValueError("Unsupported sound chunk")
                samples = bytearray(raw[start+8:end])
            offset = end+(size&1)
        if common is None or samples is None:
            raise ValueError("Missing audio")
        count,rate,channels,width = common
        little = False
    else:
        samples=compressed_pcm(raw,timing=timing)
        count=len(samples)//2
        rate,channels,width,little=16000,1,2,True
    if len(samples) != width*channels*count:
        raise ValueError("Incomplete audio")
    return samples,count,rate,channels,width,little


def check_pcm(count, rate, channels, width):
    if (channels not in (1,2) or width not in (1,2,3,4)
            or not 8000 <= rate <= 48000 or not (rate+3)//4 <= count <= 20*rate
            or count*channels*width > LIMIT):
        raise ValueError("Unsupported recording")


def recognizer():
    root = Path("/models/approved")
    digest = os.environ["THINKFRAME_SPEECH_DIGEST"]
    manifest=approved_model(root, Path("/models/manifest.json"), digest)
    import torch
    from transformers import Wav2Vec2CTCTokenizer, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

    torch.set_num_threads(2)
    device = os.getenv("THINKFRAME_SPEECH_DEVICE", "cpu")
    if device == "cuda":
        from admission import admit_cuda
        if not os.environ.get("THINKFRAME_GPU_UUID"):
            raise RuntimeError("Approved speech GPU identity required")
        admit_cuda(torch, int(os.environ["THINKFRAME_SPEECH_GPU_MEMORY_MIB"]),
                   maximum_mib=32768, headroom_mib=256, require_lock=True)
    elif device != "cpu" or os.getenv("THINKFRAME_SPEECH_GPU_MEMORY_MIB"):
        raise RuntimeError("Invalid speech device policy")
    tokenizer = Wav2Vec2CTCTokenizer.from_pretrained(root, local_files_only=True)
    features = Wav2Vec2FeatureExtractor.from_pretrained(root, local_files_only=True)
    model = Wav2Vec2ForCTC.from_pretrained(root, local_files_only=True, use_safetensors=True).to(device).eval()
    if features.sampling_rate != 16000 or model.config.vocab_size != len(tokenizer):
        raise ValueError("Incompatible speech profile")

    stride=getattr(model.config,"inputs_to_logits_ratio",None)
    timed_supported=(type(stride) is int and 1<=stride<=16000
                     and type(tokenizer.word_delimiter_token_id) is int)

    @torch.inference_mode()
    def decode(raw,timed=False):
        clock={} if timed else None
        samples,count,rate,channels,width,little = pcm_frames(raw,timing=clock)
        octets = torch.frombuffer(samples,dtype=torch.uint8).reshape(-1,width)
        value = torch.zeros(octets.shape[0],dtype=torch.int64)
        for index in range(width):
            value |= octets[:,index].to(torch.int64) << (8*(index if little else width-1-index))
        half = 1 << (8*width-1)
        if width==1 and little:  # RIFF's 8-bit PCM is unsigned; AIFF is signed.
            value -= half
        else:
            value = torch.where(value>=half,value-2*half,value)
        signal = value.float().view(count,channels).mean(1)/half
        if signal.abs().max().item() < 0.001:
            raise ValueError("Silent recording")
        if rate != 16000:
            signal = torch.nn.functional.interpolate(signal[None,None,:],size=count*16000//rate,
                                                     mode="linear",align_corners=False)[0,0]
        inputs = features(signal.numpy(), sampling_rate=16000, return_tensors="pt")
        logits = model(**{name:tensor.to(device) for name,tensor in inputs.items()}).logits
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite output")
        predicted=logits.argmax(-1).cpu()[0]
        if timed:
            if not timed_supported:
                raise ValueError("Caption offsets unavailable")
            decoded=tokenizer.decode(predicted,skip_special_tokens=True,output_word_offsets=True)
            offsets=decoded.word_offsets
            if not isinstance(offsets,list) or not 1<=len(offsets)<=512:
                raise ValueError("No usable timed transcript")
            duration=signal.numel()*1000//16000
            words=[]
            previous=0
            for word in offsets:
                start,end=word.get("start_offset"),word.get("end_offset")
                value=word.get("word")
                if (type(start) is not int or type(end) is not int
                    or not previous<=start<end<=predicted.numel()
                    or not isinstance(value,str) or not value.strip() or not value.isprintable()
                    or len(value.encode())>240 or any(c in value for c in "<>&") or "-->" in value):
                    raise ValueError("Invalid model offsets")
                first=start*stride*1000//16000
                last=min(duration,end*stride*1000//16000)
                if first>=last:
                    raise ValueError("Offset outside decoded audio")
                words.append([first,last,value])
                previous=end
            language=getattr(tokenizer,"target_lang",None)
            if not isinstance(language,str) or not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8}){0,3}",language):
                language=None
            result=json.dumps({"duration_ms":duration,"timing":"ctc-word-offsets","words":words,
                               "timeline_start_ms":clock.get("timeline_start_ms"),"language":language},
                              ensure_ascii=False,separators=(",",":")).encode()
            if len(result)>CAPTION_LIMIT:
                raise ValueError("Caption size")
            return result
        text = tokenizer.decode(predicted,skip_special_tokens=True).strip()
        if not text or len(text.encode())>4096 or not text.isprintable():
            raise ValueError("No usable transcript")
        return text.encode()
    return digest.encode("ascii"), decode, manifest["model_id"], manifest["revision"], device, timed_supported


def main():
    digest, decode, model_id, revision, device, timed_supported = recognizer()
    workspace=os.getenv("THINKFRAME_SPEECH_WORKSPACE","")
    if SOCKET.exists():
        if not stat.S_ISSOCK(SOCKET.lstat().st_mode):
            raise RuntimeError("Unexpected socket path")
        SOCKET.unlink()
    os.umask(0o077)
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as server:
        server.bind(str(SOCKET))
        server.listen(1)
        while True:
            conn,_ = server.accept()
            with conn:
                conn.settimeout(90)
                try:
                    with conn.makefile("rb") as stream:
                        identity=stream.read(64)
                        size=int.from_bytes(stream.read(4),"big")
                        if identity==STATUS and size==0:
                            status=json.dumps({"model":model_id,"revision":revision,
                                "digest":digest.decode("ascii"),"device":device,"workspace":workspace,"caption_offsets":timed_supported},separators=(",",":")).encode()
                            conn.sendall((0xffffffff).to_bytes(4,"big")+len(status).to_bytes(4,"big")+status)
                            continue
                        timed=bool(size&TIMED)
                        size=size&~TIMED
                        if identity!=digest or not 44<=size<=LIMIT or (timed and not timed_supported):
                            continue
                        raw = stream.read(size)
                        if len(raw) != size:
                            continue
                        result=decode(raw,timed=timed)
                        conn.sendall(len(result).to_bytes(4,"big")+result)
                except NoAudioError:
                    with __import__("contextlib").suppress(OSError):
                        conn.sendall(bytes(4))
                except Exception:
                    # No audio, transcript or model exception details in service logs.
                    with __import__("contextlib").suppress(OSError):
                        conn.sendall((0xffffffff).to_bytes(4,"big"))
                    continue


if __name__=="__main__":
    main()

"""Bounded CPU-only operations in the disconnected media child process."""
import base64
import hashlib
import io
from pathlib import Path
import subprocess
import wave

FAMILIES={"image-filter","video-frame","audio-filter","video-clip"}


def mounted(item):
    return (item["family"] in FAMILIES and item["device"]=="cpu" and item["model"]=="thinkframe-codec"
            and item["digest"]==hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def source_bytes(source):
    raw=base64.b64decode(source["data"],validate=True)
    if not 44<=len(raw)<=4194304 or hashlib.sha256(raw).hexdigest()!=source["sha256"]:
        raise ValueError()
    return raw


def still(mime,raw):
    from PIL import Image, ImageOps
    fmt={"image/png":"PNG","image/jpeg":"JPEG","image/bmp":"BMP","image/webp":"WEBP"}[mime]
    with Image.open(io.BytesIO(raw),formats=[fmt]) as frame:
        if frame.width*frame.height>4194304 or getattr(frame,"n_frames",1)!=1:
            raise ValueError()
        original=ImageOps.exif_transpose(frame).convert("RGBA")
        output=Image.new("RGB",original.size,"white")
        output.paste(original,mask=original.getchannel("A"))
        return output


def decode(raw,mime,video,filters):
    import imageio_ffmpeg
    mux={"audio/wav":"wav","audio/mpeg":"mp3","audio/aiff":"aiff",
         "video/mp4":"mov","video/quicktime":"mov","video/webm":"matroska"}[mime]
    if video and not mime.startswith("video/"):
        raise ValueError()
    # Fixed demuxers, no filenames, URLs, subtitles or user-defined filters.
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-nostdin","-protocol_whitelist","pipe",
         "-threads","1","-filter_threads","1","-max_pixels","4194304","-f",mux]
    if mux=="mov":
        cmd+=["-enable_drefs","0"]
    cmd+=["-i","pipe:0","-sn","-dn","-map_metadata","-1"]
    if video:
        cmd+=["-map","0:v:0","-an","-vf",filters,"-frames:v","48","-pix_fmt","rgb24","-f","rawvideo"]
    else:
        cmd+=["-map","0:a:0","-vn","-af",filters,"-t","10","-ac","1","-ar","16000","-f","s16le"]
    return subprocess.run(cmd+["pipe:1"],input=raw,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,check=True,timeout=25).stdout


def transform(family,operation,source,write_video):
    from PIL import Image, ImageOps
    raw=source_bytes(source)
    mime=source["mime"]
    buf=io.BytesIO()
    if family=="audio-filter":
        filters={"mono-16khz":"anull","normalize":"loudnorm=I=-18:TP=-1.5:LRA=11",
                 "fade-in":"afade=t=in:d=1","extract-soundtrack":"anull"}
        if (operation=="extract-soundtrack")!=mime.startswith("video/"):
            raise ValueError()
        pcm=decode(raw,mime,False,filters[operation])
        if not 2<=len(pcm)<=320000 or len(pcm)%2:
            raise ValueError()
        with wave.open(buf,"wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(16000)
            out.writeframes(pcm)
        return buf.getvalue()
    if family=="image-filter":
        frame=still(mime,raw)
        if operation=="square-crop":
            frame=ImageOps.fit(frame,(384,384),method=Image.Resampling.LANCZOS)
        else:
            frame.thumbnail((384,384),Image.Resampling.LANCZOS)
            frame={"resize-png":lambda f:f,"rotate-right":lambda f:f.transpose(Image.Transpose.ROTATE_270),
                   "mirror":ImageOps.mirror,"grayscale":ImageOps.grayscale,"contrast":ImageOps.autocontrast}[operation](frame)
    else:
        start,seconds={"frame-0s":(0,1),"frame-1s":(1,1),"frame-3s":(3,1),
                       "clip-0-3s":(0,3),"clip-3-6s":(3,3),"clip-0-6s":(0,6)}[operation]
        if (family=="video-frame")!=operation.startswith("frame-"):
            raise ValueError()
        filters=(f"trim=start={start}:duration={seconds},setpts=PTS-STARTPTS,fps=8,"
                 "scale=192:192:force_original_aspect_ratio=decrease,pad=192:192:(ow-iw)/2:(oh-ih)/2")
        frames=decode(raw,mime,True,filters)
        stride=192*192*3
        if len(frames)%stride or not stride<=len(frames)<=seconds*8*stride:
            raise ValueError()
        images=[Image.frombytes("RGB",(192,192),frames[i:i+stride]) for i in range(0,len(frames),stride)]
        if family=="video-clip":
            return write_video(images,8)
        frame=images[0]
    frame.save(buf,format="PNG")
    return buf.getvalue()

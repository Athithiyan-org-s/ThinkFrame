"""Isolated, serial, offline speech recognition. No database or network access."""
import io
import os
from pathlib import Path
import socket
import stat
import wave

from provenance import approved_model

SOCKET = Path("/run/thinkframe/speech/recognizer.sock")
LIMIT = 4 * 1024 * 1024


def recognizer():
    root = Path("/models/approved")
    digest = os.environ["THINKFRAME_SPEECH_DIGEST"]
    approved_model(root, Path("/models/manifest.json"), digest)
    import torch
    from transformers import Wav2Vec2CTCTokenizer, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

    torch.set_num_threads(2)
    device = os.getenv("THINKFRAME_SPEECH_DEVICE", "cpu")
    if device == "cuda":
        from admission import admit_cuda
        admit_cuda(torch, int(os.environ["THINKFRAME_SPEECH_GPU_MEMORY_MIB"]),
                   maximum_mib=32768, headroom_mib=256, require_lock=True)
    elif device != "cpu" or os.getenv("THINKFRAME_SPEECH_GPU_MEMORY_MIB"):
        raise RuntimeError("Invalid speech device policy")
    tokenizer = Wav2Vec2CTCTokenizer.from_pretrained(root, local_files_only=True)
    features = Wav2Vec2FeatureExtractor.from_pretrained(root, local_files_only=True)
    model = Wav2Vec2ForCTC.from_pretrained(root, local_files_only=True, use_safetensors=True).to(device).eval()
    if features.sampling_rate != 16000 or model.config.vocab_size != len(tokenizer):
        raise ValueError("Incompatible speech profile")

    @torch.inference_mode()
    def decode(raw):
        with wave.open(io.BytesIO(raw), "rb") as wav:
            count, rate, channels = wav.getnframes(), wav.getframerate(), wav.getnchannels()
            if (channels not in (1, 2) or wav.getsampwidth() != 2 or wav.getcomptype() != "NONE"
                    or not 8000 <= rate <= 48000 or not rate//4 <= count <= 20*rate):
                raise ValueError("Unsupported recording")
            samples = bytearray(wav.readframes(count))
            if len(samples) != 2*channels*count:
                raise ValueError("Incomplete audio")
        signal = torch.frombuffer(samples,dtype=torch.int16).float().view(count,channels).mean(1)/32768
        if signal.abs().max().item() < 0.001:
            raise ValueError("Silent recording")
        if rate != 16000:
            signal = torch.nn.functional.interpolate(signal[None,None,:],size=count*16000//rate,
                                                     mode="linear",align_corners=False)[0,0]
        inputs = features(signal.numpy(), sampling_rate=16000, return_tensors="pt")
        logits = model(**{name:tensor.to(device) for name,tensor in inputs.items()}).logits
        if not torch.isfinite(logits).all():
            raise ValueError("Nonfinite output")
        text = tokenizer.batch_decode(logits.argmax(-1).cpu(), skip_special_tokens=True)[0].strip()
        if not text or len(text.encode())>4096 or not text.isprintable():
            raise ValueError("No usable transcript")
        return text.encode()
    return digest.encode("ascii"), decode


def main():
    digest, decode = recognizer()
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
                conn.settimeout(8)
                try:
                    with conn.makefile("rb") as stream:
                        if stream.read(64) != digest:
                            continue
                        size = int.from_bytes(stream.read(4),"big")
                        if not 44 <= size <= LIMIT:
                            continue
                        raw = stream.read(size)
                        if len(raw) != size:
                            continue
                        result = decode(raw)
                        conn.sendall(len(result).to_bytes(4,"big")+result)
                except Exception:
                    # No audio, transcript or model exception details in service logs.
                    continue


if __name__=="__main__":
    main()

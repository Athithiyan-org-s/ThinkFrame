"""Bounded PCM-only caption process contract; authorization stays in the broker."""
import asyncio
import base64
import ctypes
from hashlib import sha256
import json
import os
import re
import signal
import struct
import sys
from time import monotonic

SCHEMA = "thinkframe.neural-pcm-caption.v2"
LIMIT = 4194304
OUTPUT = 16384


def execution_contract(route, source):
    if (route.get("family") not in {"speech-caption-srt", "speech-caption-vtt"}
            or route.get("device") != "cpu" or type(route.get("memory_mib")) is not int
            or not 512 <= route["memory_mib"] <= 32768
            or not isinstance(source, dict) or set(source) != {"token", "mime", "sha256", "data"}
            or source["mime"] != "audio/wav"
            or any(not isinstance(source[key], str) or not re.fullmatch(r"[a-f0-9]{64}", source[key])
                   for key in ("token", "sha256"))
            or not isinstance(source["data"], str) or len(source["data"]) > 5592408):
        raise ValueError("Exact bounded PCM caption input required")
    raw = base64.b64decode(source["data"], validate=True)
    if (not 44 <= len(raw) <= LIMIT or sha256(raw).hexdigest() != source["sha256"]
            or raw[:4] != b"RIFF" or raw[8:16] != b"WAVEfmt " or raw[36:40] != b"data"):
        raise ValueError("Canonical reviewed PCM source changed")
    total = int.from_bytes(raw[4:8], "little")
    fmt, kind, channels, rate, byte_rate, stride, bits = struct.unpack("<IHHIIHH", raw[16:36])
    size = int.from_bytes(raw[40:44], "little")
    if (fmt != 16 or kind != 1 or channels not in (1, 2) or not 8000 <= rate <= 48000
            or bits not in (8, 16, 24, 32) or stride != channels * (bits // 8)
            or byte_rate != rate * stride or total + 8 != len(raw)
            or size % stride or size < stride or size // stride > rate * 20
            or size + 44 + (size & 1) != len(raw) or size & 1 and raw[-1:] != b"\0"):
        raise ValueError("PCM range exceeds its measured sample or byte ceiling")
    return {"schema": SCHEMA, "family": route["family"], "operation": "captions-pcm",
        "memory_mib": route["memory_mib"], "source_bytes": LIMIT, "caption_bytes": 0,
        "output_bytes": OUTPUT,
        "output_mime": "application/x-subrip" if route["family"] == "speech-caption-srt" else "text/vtt",
        "wall_seconds": 100, "cpu_seconds": 180,
        "parameters": {"audio_ms": 20000, "words": 512, "cues": 128, "timing": "ctc-word-offsets",
            "container": "pcm-wav", "generator_cpu_seconds": 20, "speech_cpu_seconds": 160,
            "speech_wall_seconds": 80, "codec_delegation": False}}


def parent_death(parent):
    # This profile has no codec subprocess. The independently supervised speech
    # process sees the Unix connection close if this narrow wrapper disappears.
    libc = ctypes.CDLL(None, use_errno=True)
    if parent <= 1 or os.getppid() != parent or libc.prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent:
        raise RuntimeError("PCM supervisor identity unavailable")


async def _release(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except OSError:
        return False
    try:
        async with asyncio.timeout(5):
            await proc.wait()
            try:
                os.killpg(proc.pid, 0)
            except ProcessLookupError:
                return True
    except (TimeoutError, OSError):
        pass
    return False


class PCMRunner:
    def __init__(self):
        self.poisoned = False
        self.pending_cleanup = set()

    def uncertain_spawn(self, spawning):
        self.poisoned = True
        async def collect():
            try:
                child = await asyncio.shield(spawning)
            except (OSError, RuntimeError, ValueError, asyncio.CancelledError):
                return
            await _release(child)
        task = asyncio.create_task(collect())
        self.pending_cleanup.add(task)
        task.add_done_callback(self.pending_cleanup.discard)

    async def run(self, raw, reader, entrypoint, started):
        if self.poisoned:
            raise RuntimeError("PCM process release requires reconciliation")
        proc = None
        exchange = closed = None
        try:
            spawning = asyncio.create_task(asyncio.create_subprocess_exec(sys.executable, entrypoint,
                "compute-pcm", str(os.getpid()), start_new_session=True,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, limit=4096))
            try:
                async with asyncio.timeout(5):
                    proc = await asyncio.shield(spawning)
            except (TimeoutError, asyncio.CancelledError):
                self.uncertain_spawn(spawning)
                raise
            async def transfer():
                proc.stdin.write(raw)
                await proc.stdin.drain()
                proc.stdin.close()
                await proc.stdin.wait_closed()
                output = bytearray()
                while block := await proc.stdout.read(4096):
                    if len(output) + len(block) > OUTPUT:
                        raise ValueError("PCM caption output exceeded its ceiling")
                    output.extend(block)
                await proc.wait()
                return bytes(output)
            exchange = asyncio.create_task(transfer())
            closed = asyncio.create_task(reader.read(1))
            # The final five seconds belong to process collection, within the
            # independently reviewed hundred-second aggregate attempt hold.
            remaining = 95 - (monotonic() - started)
            if remaining <= 0:
                raise TimeoutError("PCM startup exceeded its admitted window")
            done, _ = await asyncio.wait({exchange, closed}, timeout=remaining,
                                        return_when=asyncio.FIRST_COMPLETED)
            if closed in done or exchange not in done:
                raise TimeoutError("PCM generation interrupted")
            output = exchange.result()
            if proc.returncode != 0 or not 44 <= len(output) <= OUTPUT:
                raise ValueError("PCM generation did not publish a complete receipt")
            return output
        finally:
            try:
                if proc is not None:
                    cleanup = asyncio.create_task(_release(proc))
                    try:
                        released = await asyncio.shield(cleanup)
                    except asyncio.CancelledError:
                        released = await cleanup
                        if not released:
                            self.poisoned = True
                        raise
                    if not released:
                        self.poisoned = True
                        raise RuntimeError("PCM process release is unresolved")
            finally:
                pending = [task for task in (exchange, closed) if task is not None]
                for task in pending:
                    task.cancel()
                await asyncio.gather(*pending, return_exceptions=True)

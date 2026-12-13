"""Optional shared Linux device lease, held until process exit."""
import fcntl
import os
import stat

_descriptor = None


def reserve_gpu():
    global _descriptor
    path = os.getenv("THINKFRAME_GPU_LOCK_FILE")
    if not path or _descriptor is not None:
        return
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Expected a GPU lock file")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except Exception:
        os.close(fd)
        raise RuntimeError("GPU slot unavailable") from None
    _descriptor = fd

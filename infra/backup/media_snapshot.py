"""Encrypt an operator-frozen thinkframe-media tree or recover a private copy.

Linux only. No network, Storage credentials, extraction of supplied filenames
outside the bucket grammar, or writes to existing objects.
"""
import argparse
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import tempfile

MAGIC = b"ThinkFrame private media snapshot v1\n"
HEADER = struct.Struct("!HI")
UUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
KEY = re.compile(rf"{UUID}/{UUID}/{UUID}\.(?:png|jpg|webp|bmp|wav|mp3|aiff|mp4|webm|mov)")
DIGEST = re.compile(r"[0-9a-f]{64}")
MAX_OBJECTS = 20000
MAX_FILE = 32 * 1024**2
MAX_BYTES = 128 * 1024**3


def require(condition):
    if not condition:
        raise ValueError("Media recovery boundary refused")


def directory(path, private=True):
    require(path.is_absolute() and path.resolve(strict=True) == path)
    info = path.stat()
    require(stat.S_ISDIR(info.st_mode))
    if private:
        require(info.st_uid == os.getuid() and info.st_mode & 0o077 == 0)


@contextmanager
def regular(path, *, parent=None, private=False):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
        if private:
            require(info.st_uid == os.getuid() and info.st_mode & 0o077 == 0)
        yield stream, info


def frames(root, output, dump_hash):
    output.write(MAGIC + bytes.fromhex(dump_hash))
    count = total = folders = 0
    def fail(error):
        raise error
    for current, children, files, parent in os.fwalk(root, follow_symlinks=False, onerror=fail):
        relative = Path(current).relative_to(root)
        children.sort()
        for child in children:
            folders += 1
            require(folders <= 2*MAX_OBJECTS and len(relative.parts) < 2 and re.fullmatch(UUID,child))
            info = os.stat(child,dir_fd=parent,follow_symlinks=False)
            require(stat.S_ISDIR(info.st_mode) and info.st_dev == root.stat().st_dev)
        for name in sorted(files):
            key = (relative/name).as_posix()
            require(KEY.fullmatch(key))
            with regular(name,parent=parent) as (stream, before):
                count += 1
                size = before.st_size
                total += size
                require(before.st_dev == root.stat().st_dev and 0 < size <= MAX_FILE)
                require(count <= MAX_OBJECTS and total <= MAX_BYTES)
                output.write(HEADER.pack(len(key),size))
                output.write(key.encode("ascii"))
                digest = hashlib.sha256()
                while size:
                    chunk = stream.read(min(size,65536))
                    require(chunk)
                    digest.update(chunk)
                    output.write(chunk)
                    size -= len(chunk)
                after = os.fstat(stream.fileno())
                require(not stream.read(1) and before.st_size == after.st_size
                        and before.st_mtime_ns == after.st_mtime_ns and before.st_ctime_ns == after.st_ctime_ns)
                output.write(digest.digest())
    output.write(HEADER.pack(0,0))
    return count,total


def recover(stream, root, dump_hash):
    def read(size):
        block = stream.read(size)
        require(len(block)==size)
        return block
    require(read(len(MAGIC))==MAGIC and read(32).hex()==dump_hash)
    count = total = 0
    while True:
        length,size=HEADER.unpack(read(HEADER.size))
        if not length and not size:
            require(not stream.read(1))
            return count,total
        count += 1
        total += size
        require(count <= MAX_OBJECTS and total <= MAX_BYTES)
        require(1 <= length <= 128 and 1 <= size <= MAX_FILE)
        key = read(length).decode("ascii")
        require(KEY.fullmatch(key))
        path = root/key
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        digest = hashlib.sha256()
        with path.open("xb") as target:
            while size:
                chunk = read(min(size,65536))
                target.write(chunk)
                digest.update(chunk)
                size -= len(chunk)
            require(read(32)==digest.digest())
            target.flush()
            os.fsync(target.fileno())


def pack(args):
    directory(args.source,private=False)
    directory(args.output.parent)
    require(not args.output.is_relative_to(args.source))
    require(re.fullmatch(r"thinkframe-[A-Za-z0-9_-]{1,64}-[0-9]{8}T[0-9]{6}Z\.media\.age",args.output.name))
    require(re.fullmatch(r"age1[a-z0-9]{20,100}",args.recipient))
    with tempfile.NamedTemporaryFile(dir=args.output.parent,prefix=".encrypted-") as ciphertext:
        with subprocess.Popen(["/usr/bin/age","--encrypt","--recipient",args.recipient],
                              stdin=subprocess.PIPE,stdout=ciphertext,stderr=subprocess.DEVNULL) as process:
            with process.stdin as stream:
                count,total=frames(args.source,stream,args.dump_sha256)
            require(process.wait()==0)
        os.fsync(ciphertext.fileno())
        ciphertext.seek(0)
        digest=hashlib.file_digest(ciphertext,"sha256").hexdigest()
        os.link(ciphertext.name,args.output)
    print(f"Media objects {count} bytes {total} SHA256 {digest} {args.output.name}")


def unpack(args):
    require(args.confirm_disposable and DIGEST.fullmatch(args.media_sha256))
    directory(args.destination)
    require(args.identity.is_absolute() and args.identity.resolve(strict=True)==args.identity)
    with regular(args.archive) as (ciphertext, info),regular(args.identity,private=True) as (key, key_info):
        require(0 < key_info.st_size <= 8192 and 0 < info.st_size <= MAX_BYTES+256*1024**2)
        require(hashlib.file_digest(ciphertext,"sha256").hexdigest()==args.media_sha256)
        ciphertext.seek(0)
        # The fresh output directory stays private. A failed process cannot
        # publish an incomplete snapshot with a recovery receipt.
        root=Path(tempfile.mkdtemp(prefix="thinkframe_restore_",dir=args.destination))
        bucket=root/"thinkframe-media"
        bucket.mkdir(mode=0o700)
        with subprocess.Popen(["/usr/bin/age","--decrypt","--identity",f"/proc/self/fd/{key.fileno()}"],
                              pass_fds=(key.fileno(),),stdin=ciphertext,stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as process:
            with process.stdout as stream:
                count,total=recover(stream,bucket,args.dump_sha256)
            require(process.wait()==0)
        with (root/"RECOVERED").open("x") as receipt:
            receipt.write(f"dump {args.dump_sha256}\nmedia {args.media_sha256}\nobjects {count}\nbytes {total}\n")
            receipt.flush()
            os.fsync(receipt.fileno())
        print(root)


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump-sha256",required=True)
    commands=parser.add_subparsers(dest="command",required=True)
    create=commands.add_parser("pack")
    create.add_argument("--source",type=Path,required=True)
    create.add_argument("--output",type=Path,required=True)
    create.add_argument("--recipient",required=True)
    restore=commands.add_parser("unpack")
    restore.add_argument("--destination",type=Path,required=True)
    restore.add_argument("--identity",type=Path,required=True)
    restore.add_argument("--archive",type=Path,required=True)
    restore.add_argument("--media-sha256",required=True)
    restore.add_argument("--confirm-disposable",action="store_true",required=True)
    args=parser.parse_args()
    require(os.getuid()!=0 and DIGEST.fullmatch(args.dump_sha256))
    (pack if args.command=="pack" else unpack)(args)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError):
        sys.exit("Media snapshot unavailable. Never use a directory without its RECOVERED receipt.")

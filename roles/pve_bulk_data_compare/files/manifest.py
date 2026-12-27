"""Write one JSON line for each entry below a directory, folder by folder in byte order of the names."""
import hashlib
import json
import os
import stat
import sys
import tempfile
from pathlib import Path

KINDS = (
    (stat.S_ISREG, "file"), (stat.S_ISDIR, "directory"), (stat.S_ISLNK, "symlink"), (stat.S_ISBLK, "block_device"),
    (stat.S_ISCHR, "char_device"), (stat.S_ISFIFO, "fifo"), (stat.S_ISSOCK, "socket"),
)
root, destination = map(Path, sys.argv[1:3])


def record(path):
    info = path.lstat()
    mode = info.st_mode
    kind = next((name for test, name in KINDS if test(mode)), "other")
    item = {
        "path": "." if path == root else str(path.relative_to(root)), "type": kind, "size": info.st_size,
        "mode": stat.S_IMODE(mode), "uid": info.st_uid, "gid": info.st_gid, "mtime_ns": info.st_mtime_ns,
        "link_target": os.readlink(path) if kind == "symlink" else None,
    }
    if kind == "file":
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
                digest.update(block)
        item["sha256"] = digest.hexdigest()
    return item


descriptor, temporary_name = tempfile.mkstemp(prefix=destination.name + ".", dir=destination.parent)
os.close(descriptor)
temporary = Path(temporary_name)
with temporary.open("w", encoding="utf-8") as output:
    stack = [root]
    while stack:
        current = stack.pop()
        output.write(json.dumps(record(current), sort_keys=True, separators=(",", ":")) + "\n")
        if current.is_dir() and not current.is_symlink():
            stack.extend(sorted(current.iterdir(), key=lambda entry: os.fsencode(entry.name), reverse=True))
    output.flush()
    os.fsync(output.fileno())
os.replace(temporary, destination)

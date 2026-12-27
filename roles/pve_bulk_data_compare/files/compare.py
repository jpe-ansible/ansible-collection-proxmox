"""Compare two manifests and write each kind of difference to its own file. Exit 1 on any difference."""
import json
import os
import sys
import tempfile
from pathlib import Path

source, target, prefix = map(Path, sys.argv[1:4])


def order(item):
    """The manifest lists a folder's content before the folder's next sibling, so paths compare part by part."""
    return [] if item["path"] == "." else os.fsencode(item["path"]).split(b"/")


def rows(path):
    previous = None
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if previous is not None and order(item) <= previous:
                raise RuntimeError(f"manifest {path} is not strictly path-sorted")
            previous = order(item)
            yield item


def atomic(path, records):
    descriptor, temporary_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    os.close(descriptor)
    with open(temporary_name, "w", encoding="utf-8") as handle:
        for item in records:
            handle.write(json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary_name, path)


def without_digest(item):
    return {key: value for key, value in item.items() if key != "sha256"}


a, b = rows(source), rows(target)
left, right = next(a, None), next(b, None)
only_target, only_source, metadata, content = [], [], [], []
while left is not None or right is not None:
    if right is None or left is not None and order(left) < order(right):
        only_source.append(left)
        left = next(a, None)
    elif left is None or order(right) < order(left):
        only_target.append(right)
        right = next(b, None)
    else:
        if left["type"] == right["type"] == "file" and left.get("sha256") != right.get("sha256"):
            content.append({"path": left["path"], "source": left.get("sha256"), "target": right.get("sha256")})
        if without_digest(left) != without_digest(right):
            metadata.append({"path": left["path"], "source": left, "target": right})
        left, right = next(a, None), next(b, None)

atomic(Path(f"{prefix}.source-only.jsonl"), only_source)
atomic(Path(f"{prefix}.target-only.jsonl"), only_target)
atomic(Path(f"{prefix}.metadata-differences.jsonl"), metadata)
atomic(Path(f"{prefix}.content-differences.jsonl"), content)
summary = {
    "source_only": len(only_source), "target_only": len(only_target),
    "metadata_differences": len(metadata), "content_differences": len(content),
}
atomic(Path(f"{prefix}.summary.jsonl"), [summary])
print(json.dumps(summary, sort_keys=True))
sys.exit(1 if any(summary.values()) else 0)

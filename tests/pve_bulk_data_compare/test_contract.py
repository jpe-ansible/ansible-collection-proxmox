import json
import subprocess
import sys
from pathlib import Path

ROLE = Path(__file__).resolve().parents[2] / "roles" / "pve_bulk_data_compare"


def test_manifest_classification(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    payload = data / "payload"
    payload.write_bytes(b"first")
    (data / "old").touch()
    # A folder, its content and a sibling whose name sorts before the separator.
    (data / "folder/nested").mkdir(parents=True)
    (data / "folder-copy").touch()
    source, target = tmp_path / "source", tmp_path / "target"
    manifest = [sys.executable, ROLE / "files/manifest.py", data]
    compare = [sys.executable, ROLE / "files/compare.py", source, target, tmp_path / "result"]
    subprocess.run([*manifest, source], check=True, timeout=10)
    subprocess.run([*manifest, target], check=True, timeout=10)
    subprocess.run(compare, check=True, timeout=10)

    (data / "old").rename(data / "new")
    payload.write_bytes(b"second")
    subprocess.run([*manifest, target], check=True, timeout=10)
    assert subprocess.run(compare, check=False, timeout=10).returncode == 1
    for kind, path in (("source-only", "old"), ("target-only", "new"), ("content-differences", "payload")):
        assert json.loads((tmp_path / f"result.{kind}.jsonl").read_text())["path"] == path
    metadata = (tmp_path / "result.metadata-differences.jsonl").read_text().splitlines()
    assert "payload" in [json.loads(line)["path"] for line in metadata]

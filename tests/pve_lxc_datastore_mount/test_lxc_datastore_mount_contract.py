"""Exercise the role's live reconciliation decisions against pct/findmnt stubs."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYBOOK = "tests/pve_lxc_datastore_mount/verify_reconcile.yml"


def run_fixture(tmp_path: Path, mode: str) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["ANSIBLE_LOCAL_TEMP"] = str(tmp_path / "ansible-local")
    environment["ANSIBLE_REMOTE_TEMP"] = str(tmp_path / "ansible-remote")
    return subprocess.run(
        [
            "ansible-playbook",
            PLAYBOOK,
            "-i",
            "localhost,",
            "-c",
            "local",
            "--extra-vars",
            json.dumps(
                {
                    "pve_lxc_datastore_mount_fixture_dir": str(tmp_path),
                    "pve_lxc_datastore_mount_fixture_mode": mode,
                }
            ),
        ],
        cwd=REPO_ROOT,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )


def test_mismatch_sets_mount_and_weight_but_restarts_only_for_running_mount_change(
    tmp_path: Path,
) -> None:
    result = run_fixture(tmp_path, "mixed")
    assert result.returncode == 0, result.stdout + result.stderr

    commands = (tmp_path / "pct.log").read_text().splitlines()
    assert "set 900 --mp0 /srv/dataset,mp=/mnt/store,backup=0" in commands
    assert "set 900 --cpuunits 50" in commands
    assert "set 900 --protection 0" in commands
    assert "set 900 --protection 1" in commands
    assert "reboot 900" in commands

    # A matching CT is untouched; CPU-only drift and a stopped CT do not reboot.
    assert not any(line.startswith(("set 901 ", "reboot 901")) for line in commands)
    assert "set 904 --cpuunits 50" in commands
    assert not any(line.startswith(("set 904 --mp0", "reboot 904")) for line in commands)
    assert "set 905 --mp0 /srv/dataset,mp=/mnt/store,backup=0" in commands
    assert "reboot 905" not in commands

    # The absent CT reports a visible skip and is not passed to pct set.
    assert "LXC 902 is not present (`pct status` failed); skipping its datastore mount and CPU weight." in result.stdout
    assert not any(line.startswith(("set 902 ", "reboot 902")) for line in commands)
    assert "changed=5" in result.stdout


def test_matching_configuration_reports_no_change(tmp_path: Path) -> None:
    result = run_fixture(tmp_path, "insync")
    assert result.returncode == 0, result.stdout + result.stderr

    commands = (tmp_path / "pct.log").read_text().splitlines()
    assert not any(line.startswith(("set ", "reboot ")) for line in commands)
    assert "changed=0" in result.stdout


@pytest.mark.parametrize("mode", ["missing_source", "same_source", "unreadable_root", "empty_path"])
def test_invalid_mount_never_writes(tmp_path: Path, mode: str) -> None:
    result = run_fixture(tmp_path, mode)
    assert result.returncode != 0
    reason = "absolute paths" if mode == "empty_path" else "must be an exact findmnt mountpoint"
    assert reason in result.stdout + result.stderr
    assert not (tmp_path / "pct.log").read_text()

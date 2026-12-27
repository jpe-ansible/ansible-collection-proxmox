"""Run a disposable supervisor with inert commands and synthetic telemetry."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

FILES = Path(__file__).resolve().parents[2] / "roles/pve_full_system_stress/files"


@pytest.mark.parametrize(
    "reason,settings",
    [
        ("invalid_memory_ecc_value", {"ecc": "unknown"}),
        ("previous_stage_incomplete", {"previous": "memory"}),
        ("dimm_layout_unavailable", {"stage": "memory"}),
        ("edac_counters_unavailable", {"ecc": "true", "edac": "return 2"}),
        ("edac_ue_before_stage", {"ecc": "true", "edac": "echo '0 1'"}),
        ("kernel_journal_unavailable", {"journalctl": "exit 2"}),
        ("mce_detected", {"journalctl": "echo 'machine check'"}),
        ("xid_detected", {"journalctl": "echo 'Xid 1'"}),
        ("serving_unit_active", {"pct": 'if [ "$1" = list ]; then echo "101 running"; else echo llama.service; fi'}),
        ("serving_guard_unavailable", {"pct": "exit 2"}),
        ("cpu_temperature_limit", {"cpu": "return 1"}),
        ("cpu_temperature_sensor_unavailable", {"cpu": "return 2"}),
        ("gpu_temperature_limit", {"gpu": 1}),
        ("gpu_telemetry_unavailable", {"gpu": 2}),
        ("nvme_critical_warning", {"stage": "storage", "nvme": 1}),
        ("nvme_telemetry_unavailable", {"stage": "storage", "nvme": 2}),
        ("invalid_component_arguments", {"args": ["other"]}),
        ("empty_component_command", {"args": ["--component", ""]}),
        ("no_components_started", {"args": []}),
        ("workload_failed", {"args": ["--component", "", "false"]}),
        ("runtime_limit_or_signal", {"cpu": 'kill -TERM "$$"', "owner": "other"}),
        ("", {"future": "gpu"}),
        ("", {"future": ""}),
    ],
)
def test_stage_outcome(tmp_path, reason, settings):
    stage = tmp_path / "stage.sh"
    shutil.copyfile(FILES / "pve_full_system_stress_stage.sh", stage)
    for command, body in {
        "logger": 'echo "$*"',
        "systemctl": 'echo "$*" >> stops',
        "journalctl": settings.get("journalctl", ":"),
        "dmidecode": ":",
        "pct": settings.get("pct", ":"),
    }.items():
        executable = tmp_path / command
        executable.write_text(f"#!/bin/sh\n{body}\n")
        executable.chmod(0o700)
    guards = tmp_path / "guards.sh"
    guards.write_text(
        'source "$LIBRARY"\n'
        f"edac_counts() {{ {settings.get('edac', 'echo not_applicable')}; }}\n"
        f"sample_cpu() {{ {settings.get('cpu', ':')}; }}\n"
        f"sample_gpu() {{ return {settings.get('gpu', 0)}; }}\n"
        f"sample_nvme() {{ return {settings.get('nvme', 0)}; }}\n"
    )
    lock = tmp_path / "lock"
    lock.mkdir()
    owner = settings.get("owner", "run")
    (lock / "run-id").write_text(owner)
    future = settings.get("future", "gpu,combined")
    result = subprocess.run(
        [
            "bash", str(stage), "run", settings.get("stage", "cpu"), "60", "30", "90",
            "true" if "gpu" in settings else "false", "now", "101", "^llama",
            settings.get("previous", ""), future, "fixture", "", str(lock), str(guards),
            settings.get("ecc", "false"), *settings.get("args", ["--component", "", "true"]),
        ],
        cwd=tmp_path, check=False, capture_output=True, text=True, timeout=10,
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}",
             "LIBRARY": str(FILES / "pve_full_system_stress_guards.sh")},
    )
    stops = tmp_path / "stops"
    if reason:
        assert result.returncode != 0
        assert f"event=campaign_end outcome=abort reason={reason} " in result.stdout, result
        assert stops.read_text().splitlines() == [
            f"stop pve-full-system-stress-run-{name}.timer pve-full-system-stress-run-{name}.service"
            for name in future.split(",")
        ]
    else:
        assert result.returncode == 0, result
        assert not stops.exists()
        assert ("event=campaign_end outcome=success" in result.stdout) == (not future)
    keep = bool(future and not reason)
    assert stage.exists() == guards.exists() == keep
    assert lock.exists() == (keep or owner != "run")
    if lock.exists():
        assert (lock / "run-id").read_text() == owner

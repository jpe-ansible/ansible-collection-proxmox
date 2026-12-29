"""Exercise stage validation and real scheduling tasks without host changes."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFY_SELECTION = ROOT / "tests/pve_full_system_stress/verify_stage_selection.yml"
VERIFY_SCHEDULE = ROOT / "tests/pve_full_system_stress/verify_schedule.yml"
VERIFY_STATUS = ROOT / "tests/pve_full_system_stress/verify_status.yml"
VERIFY_ABORT = ROOT / "tests/pve_full_system_stress/verify_abort.yml"
STATUS_FIXTURE = ROOT / "tests/pve_full_system_stress/fixtures/absent-stage-unit-status.txt"
RUN_ID = "01234567-89ab-cdef-0123-456789abcdef"
ALL_STAGES = ["memory", "cpu", "storage", "gpu", "combined"]


class StageSelection(unittest.TestCase):
    def run_playbook(self, playbook: Path, extra_vars: dict[str, object] | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        command = ["ansible-playbook", str(playbook), "-i", "localhost,", "-c", "local"]
        if playbook in (VERIFY_SCHEDULE, VERIFY_STATUS):
            command.extend(["--tags", "pve_full_system_stress"])
        if extra_vars:
            command.extend(["-e", json.dumps(extra_vars)])
        return subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=False)

    def test_default_subset_and_minimum_duration(self) -> None:
        result = self.run_playbook(VERIFY_SELECTION)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_schedule_uses_only_selected_stages(self) -> None:
        for stages in (ALL_STAGES, ["gpu", "combined"]):
            with self.subTest(stages=stages), tempfile.TemporaryDirectory() as temp:
                temp_path = Path(temp)
                bin_dir = temp_path / "bin"
                bin_dir.mkdir()
                log = temp_path / "systemd-run.log"
                for command, body in {
                    "date": '#!/bin/sh\nprintf "1000\\n"\n',
                    "logger": "#!/bin/sh\nexit 0\n",
                    "systemd-run": '#!/bin/sh\nprintf "%s\\n" "$*" >> "$MOCK_SYSTEMD_RUN_LOG"\n',
                }.items():
                    executable = bin_dir / command
                    executable.write_text(body, encoding="utf-8")
                    executable.chmod(0o755)

                result = self.run_playbook(
                    VERIFY_SCHEDULE,
                    {"pve_full_system_stress_stages": stages},
                    {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "MOCK_SYSTEMD_RUN_LOG": str(log)},
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                scheduled = log.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(scheduled), len(stages))
                self.assertEqual(
                    [next(stage for stage in ALL_STAGES if f"-{RUN_ID}-{stage}" in line) for line in scheduled],
                    stages,
                )
                delay = 1
                for stage, command in zip(stages, scheduled, strict=True):
                    limit = {"memory": 360, "cpu": 60, "storage": 300, "gpu": 60, "combined": 180}[stage]
                    self.assertIn(f"--on-active={delay}s ", command)
                    self.assertIn(f"--property=RuntimeMaxSec={limit}s ", command)
                    self.assertIn("--property=TimeoutStopSec=15s ", command)
                    self.assertIn("--property=KillMode=control-group ", command)
                    self.assertIn(f"{RUN_ID} {stage} {limit} 30 90 ", command)
                    delay += limit + 10

    def test_status_reports_selected_and_skipped_stages_from_target_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            bin_dir = temp_path / "bin"
            bin_dir.mkdir()
            fixture_text = STATUS_FIXTURE.read_text(encoding="utf-8").splitlines()[-1]
            for command, body in {
                "systemctl": f"#!/bin/sh\nprintf '%s\\n' '{fixture_text}'\n",
                "journalctl": "#!/bin/sh\nexit 0\n",
            }.items():
                executable = bin_dir / command
                executable.write_text(body, encoding="utf-8")
                executable.chmod(0o755)
            result = self.run_playbook(
                VERIFY_STATUS,
                {
                    "pve_full_system_stress_stages": ["gpu", "combined"],
                    "pve_full_system_stress_run_id": RUN_ID,
                },
                {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("selected_stages=gpu,combined", result.stdout)
            self.assertIn("skipped_stages=memory,cpu,storage", result.stdout)
            self.assertIn("unit_gpu_timer=success,not-found,inactive,dead", result.stdout)
            self.assertNotIn("unit_storage_timer=", result.stdout)

    def test_abort_keeps_the_lock_while_a_stage_does_not_stop(self) -> None:
        for active, lock_stays in (("exit 0", False), ("echo stage.service", True), ("exit 1", True)):
            with self.subTest(active=active), tempfile.TemporaryDirectory() as temp:
                temp_path = Path(temp)
                bin_dir = temp_path / "bin"
                bin_dir.mkdir()
                for command, body in {"systemctl": active, "logger": "exit 0"}.items():
                    executable = bin_dir / command
                    executable.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
                    executable.chmod(0o755)
                lock = temp_path / "lock"
                lock.mkdir()
                (lock / "run-id").write_text(RUN_ID, encoding="utf-8")
                result = self.run_playbook(
                    VERIFY_ABORT,
                    {
                        "pve_full_system_stress_run_id": RUN_ID,
                        "pve_full_system_stress_active_path": str(lock),
                        "pve_full_system_stress_stage_script_path": str(temp_path / "stage"),
                        "pve_full_system_stress_guard_script_path": str(temp_path / "guards"),
                    },
                    {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(lock.exists(), lock_stays, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()

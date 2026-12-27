"""The driver role never chooses a kernel or resets a limit it does not own; it follows the running kernel."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "roles/nvidia_driver"


def test_driver_role_follows_the_running_kernel() -> None:
    tasks = "".join(path.read_text(encoding="utf-8") for path in (DRIVER / "tasks").glob("*.yml"))
    assert "proxmox-boot-tool" not in tasks
    defaults = yaml.safe_load((DRIVER / "defaults/main.yml").read_text(encoding="utf-8"))
    assert defaults["nvidia_driver_kernel_version"] == "{{ ansible_kernel }}"


def test_no_declared_cap_leaves_the_live_limit_alone() -> None:
    tasks = yaml.safe_load((DRIVER / "tasks/power_limit.yml").read_text(encoding="utf-8"))
    uncapped = [task for task in tasks if "nvidia_driver_power_limit_w is none" in task.get("when", [])]
    assert len(uncapped) == 1
    assert "nvidia-smi" not in yaml.dump(uncapped)

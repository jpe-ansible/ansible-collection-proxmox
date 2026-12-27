"""Contracts for the Proxmox upgrade package, reboot and quorum gates."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

ROLE = yaml.safe_load((ROOT / "roles/pve_upgrade/tasks/main.yml").read_text(encoding="utf-8"))
PREFLIGHT = yaml.safe_load((ROOT / "roles/pve_upgrade/tasks/preflight.yml").read_text(encoding="utf-8"))
VERIFY = yaml.safe_load((ROOT / "roles/pve_upgrade/tasks/verify.yml").read_text(encoding="utf-8"))
WAIT = yaml.safe_load((ROOT / "roles/pve_upgrade/tasks/wait_full_quorum.yml").read_text(encoding="utf-8"))
DEFAULTS = yaml.safe_load((ROOT / "roles/pve_upgrade/defaults/main.yml").read_text(encoding="utf-8"))


def _walk(tasks):
    for task in tasks:
        yield task
        yield from _walk(task.get("block", []))


def _block() -> list[dict]:
    return next(t["block"] for t in ROLE if t.get("name") == "Upgrade the node, always returning it to normal HA scheduling")


def test_refuse_gpu_before_probing_or_changing_the_node():
    assert ROLE[0]["ansible.builtin.import_tasks"] == "refuse_gpu.yml"
    assert ROLE[1]["ansible.builtin.import_tasks"] == "preflight.yml"


def test_reboot_is_followed_by_vote_and_ha_waits() -> None:
    names = [t["name"] for t in _walk(_block() + VERIFY)]
    assert _block()[-1]["ansible.builtin.import_tasks"] == "verify.yml"
    reboot = names.index("Reboot when the running kernel differs from the selected installed kernel")
    assert names.index("Wait for every expected vote after the reboot") > reboot
    assert names.index("Wait for HA resources to clear error and fence states") > reboot
    wait_block = next(t for t in VERIFY if t.get("name") == "Wait for quorum and HA resources after reboot")
    assert wait_block["when"] == "pve_upgrade_reboot_result.rebooted | default(false)"
    assert all("when" not in t for t in wait_block["block"])
    wait = WAIT[0]
    assert wait["ansible.builtin.command"]["cmd"] == "pvecm status"
    assert "Total votes" in wait["failed_when"]
    assert wait["until"] == "pve_upgrade_cluster_status is succeeded"


def test_major_version_is_asserted_without_a_pin() -> None:
    names = [t["name"] for t in _block() + VERIFY]
    assert names.index("Query Proxmox VE version before the package upgrade") < names.index("Update apt cache")
    assert "Assert the Proxmox VE major version is unchanged" in names


def test_active_vzdump_tasks_clear_before_the_node_upgrade() -> None:
    wait = next(
        t for t in PREFLIGHT if t.get("name") == "Wait for active vzdump tasks before upgrading this node"
    )
    upgrade = next(
        t for t in ROLE if t.get("name") == "Upgrade the node, always returning it to normal HA scheduling"
    )
    assert ROLE[1]["ansible.builtin.import_tasks"] == "preflight.yml"
    assert ROLE.index(upgrade) > 1

    query = wait["block"][0]
    argv = query["ansible.builtin.command"]["argv"]
    assert argv == [
        "pvesh",
        "get",
        "/nodes/{{ pve_upgrade_node_name }}/tasks",
        "--source",
        "active",
        "--typefilter",
        "vzdump",
        "--output-format",
        "json",
    ]
    assert query["changed_when"] is False
    assert query["check_mode"] is False
    assert "length == 0" in query["until"]
    assert "pve_upgrade_vzdump_wait_timeout_seconds" in query["retries"]
    assert wait["rescue"][0]["ansible.builtin.fail"]
    assert DEFAULTS["pve_upgrade_vzdump_wait_timeout_seconds"] == 10800
    assert DEFAULTS["pve_upgrade_vzdump_poll_interval_seconds"] == 60

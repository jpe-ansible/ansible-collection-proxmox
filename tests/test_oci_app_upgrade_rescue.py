"""Offline smoke coverage for OCI app upgrade dry-run and apply paths."""

import re
import shlex
import subprocess
from socketserver import UnixStreamServer
from pathlib import Path
from typing import Callable

import pytest

pytest.register_assert_rewrite("oci_app_upgrade_rescue_harness")

from oci_app_upgrade_rescue_harness import (
    MUTATING_COMMANDS,
    PROXMOX_HOST,
    assert_no_volume_destruction,
    assert_ordered_calls,
)

pytest_plugins = ["oci_app_upgrade_rescue_harness"]


@pytest.mark.parametrize(
    "mode",
    [
        {},
        {"dry_run": False, "check": True},
        {"dry_run": False, "request": {"template": "local:vztmpl/debian-12-standard_12.7-1_amd64.tar.zst"}},
    ],
    ids=["default", "check", "unchanged"],
)
def test_default_dry_run_does_not_call_mutating_commands(
    mode: dict,
    oci_command_log: Path,
    run_oci_app_upgrade: Callable[..., subprocess.CompletedProcess[str]],
) -> None:
    result = run_oci_app_upgrade(**mode)

    assert result.returncode == 0, (
        f"ansible-playbook exited with {result.returncode}\n" f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )
    assert "no hosts matched" not in result.stdout.lower(), result.stdout
    recap = next(
        (line for line in result.stdout.splitlines() if line.startswith(PROXMOX_HOST)),
        None,
    )
    assert recap is not None, f"{PROXMOX_HOST} missing from play recap\n{result.stdout}"
    ok_count = re.search(r"\bok=(\d+)\b", recap)
    assert ok_count is not None and int(ok_count.group(1)) > 0, recap

    logged_argv = [shlex.split(line) for line in oci_command_log.read_text(encoding="utf-8").splitlines()]
    read_only_pvesh_calls = [argv for argv in logged_argv if len(argv) >= 2 and argv[:2] == ["pvesh", "get"]]
    assert read_only_pvesh_calls, f"no read-only pvesh get call reached stubs: {logged_argv}"
    mutations = [argv for argv in logged_argv if tuple(argv[:2]) in MUTATING_COMMANDS]
    assert not mutations, f"mutating commands reached stubs: {mutations}"


def test_apply_happy_path_swaps_image_and_restores_membership(
    oci_command_log: Path,
    oci_http: UnixStreamServer,
    run_oci_app_upgrade: Callable[..., subprocess.CompletedProcess[str]],
) -> None:
    result = run_oci_app_upgrade(dry_run=False, response={"PROTECTED": "1"})
    assert "fixture-value" not in result.stdout + result.stderr
    assert result.returncode == 0, (
        f"ansible-playbook exited with {result.returncode}\n" f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    )

    logged_argv = [shlex.split(line) for line in oci_command_log.read_text(encoding="utf-8").splitlines()]
    assert_ordered_calls(
        logged_argv,
        [
            ("vzdump", "123", "--storage", "archive"),
            ("ha-manager", "remove", "ct:123"),
            ("pvesr", "delete", "123-0"),
            ("pct", "shutdown", "123", "--timeout", "120", "--forceStop", "0"),
            ("pct", "set", "123", "--protection", "0"),
            ("pct", "create", "990000"),
            ("pct", "move-volume", "123", "mp0", "--target-vmid", "990000"),
            ("pct", "destroy", "123", "--purge"),
            ("pct", "create", "123"),
            ("pct", "move-volume", "990000", "mp0", "--target-vmid", "123"),
            ("pct", "destroy", "990000"),
            ("pct", "set", "123", "--protection", "1"),
            ("pct", "start", "123"),
            ("pvesr", "create-local-job", "123-0", "node-b"),
            ("ha-manager", "add", "ct:123"),
        ],
    )
    recreate = next(argv for argv in logged_argv if argv[:3] == ["pct", "create", "123"])
    assert recreate[recreate.index("--env") + 1] == "TEST=fixture-value"
    rootfs = recreate[recreate.index("--rootfs") + 1]
    assert rootfs == "local-lvm:8,acl=1,mountoptions=noatime", recreate
    requests = [(method, path) for method, path, *body in oci_http.requests]
    assert ("GET", "/health") in requests, requests
    assert not any(method == "POST" for method, path in requests), requests
    assert_no_volume_destruction(oci_command_log, logged_argv)


ROOT_DISK = {"rootfs": "local:disk,size=8G"}
LIVE_CT = {"type": "lxc", "vmid": 123, "node": "node-a"}
INPUT_GUARD = "Require each request entry"
STATE_GUARD = "Require the CT to be present"
TARGET_GUARD = "Require an explicit backup target"
MOUNT_GUARD = "Require every mpN"
MEMBERSHIP_GUARD = "Require HA recovery"
RECOVERY_GUARD = "Require the writer and a recoverable declaration"


@pytest.mark.parametrize(
    ("settings", "guard"),
    [
        ({"overrides": {"oci_app_upgrades": []}}, "Require a request"),
        ({"overrides": {"oci_app_upgrades": [{"vmid": 123}, {"vmid": "123"}]}}, "Require unique VMIDs"),
        ({"request": {"vmid": "0"}}, INPUT_GUARD),
        ({"request": {"image": ""}}, INPUT_GUARD),
        ({"request": {"template": "local:wrong"}}, INPUT_GUARD),
        ({"request": {"current_template": "local:vztmpl/../bad"}}, INPUT_GUARD),
        ({"request": {"health_url": "file:///health"}}, INPUT_GUARD),
        ({"overrides": {"proxmox_node_name": ""}}, "Require a request"),
        ({"overrides": {"pve_upgrade_reboot_timeout": 1}, "response": {"VOTES": "Quorate: No"}}, "Wait for a quorate cluster"),
        ({"response": {"PLACEMENT": []}}, "Require each requested CT"),
        ({"response": {"PLACEMENT": [LIVE_CT, LIVE_CT]}}, "Require each requested CT"),
        ({"overrides": {"oci_app_upgrade_backup_storage": ""}}, TARGET_GUARD),
        ({"overrides": {"oci_app_upgrade_holder_vmid_base": 0}}, TARGET_GUARD),
        ({"overrides": {"oci_app_upgrade_shutdown_timeout": 0}}, TARGET_GUARD),
        ({"overrides": {"oci_app_upgrade_health_retries": 0}}, TARGET_GUARD),
        ({"overrides": {"oci_app_upgrade_health_delay": -1}}, TARGET_GUARD),
        ({"response": {"ABSENT": "yes"}}, STATE_GUARD),
        ({"response": {"CONFIG": {**ROOT_DISK, "lock": "backup"}}}, STATE_GUARD),
        ({"response": {"CONFIG": {**ROOT_DISK, "unused0": "local:data"}}}, STATE_GUARD),
        ({"response": {"STATUS": {"status": "unknown"}}}, STATE_GUARD),
        ({"response": {"CONFIG": {"rootfs": "local:disk,size=500M"}}}, STATE_GUARD),
        ({"response": {"CONFIG": {"rootfs": ":disk,size=8G"}}}, STATE_GUARD),
        ({"response": {"CONFIG": {**ROOT_DISK, "mp0": "/data,mp=/data,backup=1"}}}, MOUNT_GUARD),
        ({"response": {"CONFIG": {**ROOT_DISK, "mp0": "local:data,mp=/data,backup=0"}}}, MOUNT_GUARD),
        ({"response": {"SNAPSHOTS": [{"name": "retained"}]}}, "Require no snapshot"),
        ({"response": {"HOLDER": {"rootfs": "local:other"}}}, "Require the holder VMID"),
        ({"response": {"PLACEMENT": [LIVE_CT, {"type": "qemu", "vmid": 990000, "node": "other"}]}}, "Require the holder VMID"),
        ({"overrides": {"oci_app_upgrade_backup_storage": "unknown"}}, "Require the PBS backup storage"),
        ({"response": {"TEMPLATES": "local:vztmpl/debian-12-standard_12.8-1_amd64.tar.zst"}}, "Require both templates"),
        ({"response": {"TEMPLATES": "local:vztmpl/debian-12-standard_12.7-1_amd64.tar.zst"}}, "Require both templates"),
        ({"overrides": {"oci_app_upgrade_ntfy_url": ""}}, "Require a failure notice"),
        ({"overrides": {"pve_ha_enabled": False}}, MEMBERSHIP_GUARD),
        ({"overrides": {"pve_ha_config_host": "unknown"}}, MEMBERSHIP_GUARD),
        ({"overrides": {"ansible_virtualization_type": "docker"}}, MEMBERSHIP_GUARD),
        ({"overrides": {"containers_from_tofu": {}}}, RECOVERY_GUARD),
        ({"overrides": {"pve_ha_replication_enabled_by_guest": {"guest": False}}}, RECOVERY_GUARD),
        ({"overrides": {"pve_ha_replication_suspended_targets": ["node-b"]}}, RECOVERY_GUARD),
    ],
)
def test_preflight_refuses_before_mutation(settings, guard, oci_command_log, run_oci_app_upgrade):
    result = run_oci_app_upgrade(dry_run=False, **settings)
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert guard in result.stdout.split("TASK [")[-1].split("]")[0], output
    commands = [shlex.split(line) for line in oci_command_log.read_text(encoding="utf-8").splitlines()]
    assert not [args for args in commands if tuple(args[:2]) in MUTATING_COMMANDS], commands


def test_backup_failure_with_unavailable_notice_stops_before_swap(oci_command_log, oci_http, run_oci_app_upgrade):
    oci_http.fail_notice = True
    result = run_oci_app_upgrade(dry_run=False, fail="vzdump 123")
    assert result.returncode != 0
    assert "The rescue ran" in result.stdout, result.stdout
    assert "ntfy post failed with status 503" in result.stdout
    assert [path for method, path, body in oci_http.requests if method == "POST"] == ["/notify"]
    commands = [shlex.split(line) for line in oci_command_log.read_text(encoding="utf-8").splitlines()]
    assert [tuple(args[:2]) for args in commands if tuple(args[:2]) in MUTATING_COMMANDS] == [("vzdump", "123")]
    assert_no_volume_destruction(oci_command_log, commands)

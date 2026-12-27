"""Shared offline runner and stubs for OCI app upgrade tests."""

import json
import os
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler
from socketserver import UnixStreamServer
from pathlib import Path
from typing import Callable, Iterator

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROXMOX_HOST = "oci-test"
STUBBED_COMMANDS = (
    "pct",
    "ha-manager",
    "pvesr",
    "pvesh",
    "pveam",
    "pvecm",
    "vzdump",
)
MUTATING_COMMANDS = {
    ("pct", "create"),
    ("pct", "destroy"),
    ("pct", "move-volume"),
    ("pct", "set"),
    ("pct", "shutdown"),
    ("pct", "start"),
    ("ha-manager", "add"),
    ("ha-manager", "remove"),
    ("pvesr", "create-local-job"),
    ("pvesr", "delete"),
    ("vzdump", "123"),
}


@pytest.fixture
def oci_command_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    stub_dir = tmp_path / "bin"
    stub_dir.mkdir()
    log_path = tmp_path / "commands.log"
    log_path.touch()
    stub = """#!/bin/sh
printf '%s' "${0##*/}" >> "$OCI_STUB_LOG"
for argument do
    printf ' %s' "$argument" >> "$OCI_STUB_LOG"
done
printf '\\n' >> "$OCI_STUB_LOG"
state_value() {
    case "$1" in
        ct_exists) awk '
            BEGIN { v = 1 }
            $1 == "pct" && $2 == "destroy" && $3 == "123" { v = 0 }
            $1 == "pct" && $2 == "create" && $3 == "123" { v = 1 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        holder_exists) awk '
            BEGIN { v = 0 }
            $1 == "pct" && $2 == "create" && $3 == "990000" { v = 1 }
            $1 == "pct" && $2 == "destroy" && $3 == "990000" { v = 0 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        volume_owner) awk '
            BEGIN { v = "123" }
            $1 == "pct" && $2 == "move-volume" { v = $6 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        protection) awk -v v="${OCI_PROTECTED:-0}" '
            $1 == "pct" && $2 == "set" && $3 == "123" && $4 == "--protection" { v = $5 }
            $1 == "pct" && $2 == "create" && $3 == "123" { v = 0 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        ct_status) awk '
            BEGIN { v = "running" }
            $1 == "pct" && $2 == "shutdown" && $3 == "123" { v = "stopped" }
            $1 == "pct" && $2 == "start" && $3 == "123" { v = "running" }
            $1 == "pct" && $2 == "create" && $3 == "123" { v = "stopped" }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        ha_managed) awk '
            BEGIN { v = 1 }
            $1 == "ha-manager" && $2 == "remove" && $3 == "ct:123" { v = 0 }
            $1 == "ha-manager" && $2 == "add" && $3 == "ct:123" { v = 1 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
        replication_exists) awk '
            BEGIN { v = 1 }
            $1 == "pvesr" && $2 == "delete" && $3 == "123-0" { v = 0 }
            $1 == "pvesr" && $2 == "create-local-job" && $3 == "123-0" { v = 1 }
            END { print v }
        ' "$OCI_STUB_STATE_LOG" ;;
    esac
}
command_line="${0##*/} $*"
should_fail=0
if [ -n "${OCI_STUB_FAIL-}" ]; then
    case "$command_line" in
        *"$OCI_STUB_FAIL"*) should_fail=1 ;;
    esac
fi
# OCI_STUB_FAIL_OWNER limits the failure to calls made while that vmid owns the volume.
if [ "$should_fail" -eq 1 ] && [ -n "${OCI_STUB_FAIL_OWNER-}" ] \
    && [ "$(state_value volume_owner)" != "$OCI_STUB_FAIL_OWNER" ]; then
    should_fail=0
fi
if [ "$should_fail" -eq 1 ]; then
    case "$OCI_STUB_FAIL" in
        */health*) exit 1 ;;
    esac
    if ! grep -Fq -- "$OCI_STUB_FAIL" "$OCI_STUB_FAIL_LOG"; then
        printf '%s\\n' "$OCI_STUB_FAIL" >> "$OCI_STUB_FAIL_LOG"
        exit 1
    fi
fi
# OCI_STUB_FAIL_ALSO is a second, independent fail-once pattern, for a failure inside the rescue.
if [ -n "${OCI_STUB_FAIL_ALSO-}" ]; then
    case "$command_line" in
        *"$OCI_STUB_FAIL_ALSO"*)
            if ! grep -Fq -- "$OCI_STUB_FAIL_ALSO" "$OCI_STUB_FAIL_LOG"; then
                printf '%s\\n' "$OCI_STUB_FAIL_ALSO" >> "$OCI_STUB_FAIL_LOG"
                exit 1
            fi
            ;;
    esac
fi
if [ "${0##*/}" = pct ] && [ "${1-}" = destroy ]; then
    volume_owner=$(state_value volume_owner)
    if [ "$volume_owner" = "${2-}" ]; then
        printf 'pct destroy %s while it owns mp0\\n' "${2-}" >> "$OCI_STUB_UNSAFE_LOG"
        exit 97
    fi
fi
printf '%s\\n' "$command_line" >> "$OCI_STUB_STATE_LOG"
case "${0##*/}" in
    pct)
        ;;
    ha-manager|pvesr|vzdump)
        ;;
    pvesh)
        if [ "${1-}" != "get" ]; then
            exit 2
        fi
        case "${2-}" in
            /cluster/resources)
                if [ -n "${OCI_PLACEMENT-}" ]; then echo "$OCI_PLACEMENT"; exit; fi
                printf '%s\\n' '[{"type":"lxc","vmid":123,"node":"node-a"}]'
                ;;
            /nodes/node-a/lxc/123/config)
                if [ -n "${OCI_ABSENT-}" ]; then echo "does not exist" >&2; exit 2; fi
                if [ -n "${OCI_CONFIG-}" ]; then echo "$OCI_CONFIG"; exit; fi
                if [ "$(state_value ct_exists)" != 1 ]; then
                    printf '%s\\n' "Configuration file 'nodes/node-a/lxc/123.conf' does not exist" >&2
                    exit 2
                fi
                mount=""
                if [ "$(state_value volume_owner)" = 123 ]; then
                    mount='"mp0":"local-zfs:vm-123-disk-1,mp=/data,backup=1",'
                fi
                printf '{"protection":%s,"env":"TEST=fixture-value",%s%s%s}\\n' "$(state_value protection)" "$mount" \\
                    '"rootfs":"local-lvm:vm-123-disk-0,acl=1,size=8G,mountoptions=noatime",' \\
                    '"hostname":"oci-app","ostype":"debian","unprivileged":1,"digest":"test"'
                ;;
            /nodes/node-a/lxc/123/status/current)
                if [ -n "${OCI_STATUS-}" ]; then echo "$OCI_STATUS"; exit; fi
                if [ "$(state_value ct_exists)" != 1 ]; then
                    printf '%s\\n' "Configuration file 'nodes/node-a/lxc/123.conf' does not exist" >&2
                    exit 2
                fi
                printf '{"status":"%s"}\\n' "$(state_value ct_status)"
                ;;
            /nodes/node-a/lxc/990000/config)
                if [ -n "${OCI_HOLDER-}" ]; then echo "$OCI_HOLDER"; exit; fi
                if [ "$(state_value holder_exists)" != 1 ]; then
                    printf '%s\\n' "Configuration file 'nodes/node-a/lxc/990000.conf' does not exist" >&2
                    exit 2
                elif [ "$(state_value volume_owner)" = 990000 ]; then
                    printf '%s\\n' '{"rootfs":"local-lvm:vm-990000-disk-0,size=8G","mp0":"local-zfs:vm-123-disk-1,mp=/data,backup=1"}'
                else
                    printf '%s\\n' '{"rootfs":"local-lvm:vm-990000-disk-0,size=8G"}'
                fi
                ;;
            /nodes/node-a/lxc/123/snapshot)
                if [ -n "${OCI_SNAPSHOTS-}" ]; then echo "$OCI_SNAPSHOTS"; exit; fi
                printf '%s\\n' '[{"name":"current"}]'
                ;;
            /storage)
                printf '%s\\n' '[{"storage":"archive","type":"pbs"},{"storage":"local-lvm"},{"storage":"local-zfs"}]'
                ;;
            /cluster/ha/resources)
                if [ "$(state_value ha_managed)" = 1 ]; then
                    printf '%s\\n' '[{"sid":"ct:123"}]'
                else
                    printf '%s\\n' '[]'
                fi
                ;;
            /cluster/replication)
                if [ "$(state_value replication_exists)" = 1 ]; then
                    printf '%s\\n' '[{"id":"123-0","guest":123,"source":"node-a","target":"node-b","disable":0}]'
                else
                    printf '%s\\n' '[]'
                fi
                ;;
            /cluster/ha/rules)
                echo '[{"rule":"pair","type":"node-affinity","nodes":"node-a,node-b","strict":1,"resources":"ct:123"}]'
                ;;
            /nodes/node-a/replication)
                printf '%s\\n' '[]'
                ;;
            *)
                exit 2
                ;;
        esac
        ;;
    pveam)
        if [ -n "${OCI_TEMPLATES-}" ]; then echo "$OCI_TEMPLATES"; exit; fi
        if [ "${1-} ${2-}" != "list local" ]; then
            exit 2
        fi
        printf '%s\\n' 'local:vztmpl/debian-12-standard_12.8-1_amd64.tar.zst' 'local:vztmpl/debian-12-standard_12.7-1_amd64.tar.zst'
        ;;
    pvecm)
        if [ -n "${OCI_VOTES-}" ]; then echo "$OCI_VOTES"; exit; fi
        if [ "${1-}" != "status" ]; then
            exit 2
        fi
        printf '%s\\n' 'Quorate: Yes' 'Total votes: 1' 'Highest expected: 1'
        ;;
esac
exit 0
"""
    for command in STUBBED_COMMANDS:
        executable = stub_dir / command
        executable.write_text(stub, encoding="utf-8")
        executable.chmod(0o755)

    monkeypatch.setenv("PATH", os.pathsep.join((str(stub_dir), os.environ["PATH"])))
    monkeypatch.setenv("OCI_STUB_LOG", str(log_path))
    monkeypatch.setenv("OCI_STUB_STATE_LOG", str(tmp_path / "state.log"))
    monkeypatch.setenv("OCI_STUB_FAIL_LOG", str(tmp_path / "failure.log"))
    monkeypatch.setenv("OCI_STUB_UNSAFE_LOG", str(tmp_path / "unsafe.log"))
    for log_file in ("state.log", "failure.log", "unsafe.log"):
        (tmp_path / log_file).touch()
    monkeypatch.setenv("ANSIBLE_ROLES_PATH", str(ROOT / "roles"))
    monkeypatch.delenv("OCI_STUB_FAIL", raising=False)
    return log_path


@pytest.fixture
def oci_http() -> Iterator[UnixStreamServer]:
    """Unix socket server for the role's uri health check and ntfy post."""

    class Handler(BaseHTTPRequestHandler):
        def _reply(self) -> None:
            length = int(self.headers.get("Content-Length") or 0)
            self.server.requests.append((self.command, self.path, self.rfile.read(length)))
            failing = (self.path == "/health" and self.server.fail_health) or (self.path == "/notify" and self.server.fail_notice)
            self.send_response(503 if failing else 200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_GET = do_POST = _reply

        def log_message(self, *args: object) -> None:
            pass

    # A short path keeps the fixture inside the Unix socket path limit.
    with tempfile.TemporaryDirectory() as folder, UnixStreamServer(f"{folder}/s", Handler) as server:
        server.requests = []
        server.fail_health = False
        server.fail_notice = False
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


@pytest.fixture
def run_oci_app_upgrade(
    tmp_path: Path, oci_command_log: Path, oci_http: UnixStreamServer
) -> Callable[..., subprocess.CompletedProcess[str]]:
    def run(
        *,
        dry_run: bool | None = None,
        fail: str = "",
        fail_owner: str = "",
        fail_also: str = "",
        check: bool = False,
        overrides: dict | None = None,
        response: dict | None = None,
        request: dict | None = None,
    ) -> subprocess.CompletedProcess[str]:
        home = tmp_path / "home"
        home.mkdir()
        local_tmp = tmp_path / "ansible-local"
        local_tmp.mkdir()
        inventory_path = tmp_path / "inventory.yml"
        inventory_path.write_text(
            """all:
  hosts:
    localhost:
      ansible_connection: local
  children:
    proxmox:
      hosts:
        oci-test:
          ansible_connection: local
          ansible_become: false
          proxmox_node_name: node-a
""",
            encoding="utf-8",
        )
        environment = {
            "PATH": os.environ["PATH"],
            "HOME": str(home),
            "ANSIBLE_COLLECTIONS_PATH": os.pathsep.join(
                (
                    str(ROOT / ".ansible" / "collections"),
                    str(Path.home() / ".ansible" / "collections"),
                    "/usr/share/ansible/collections",
                )
            ),
            "ANSIBLE_LOCAL_TEMP": str(local_tmp),
            "ANSIBLE_ASYNC_DIR": str(tmp_path / "ansible-async"),
            "OCI_STUB_LOG": str(oci_command_log),
            "OCI_STUB_STATE_LOG": str(tmp_path / "state.log"),
            "OCI_STUB_FAIL_LOG": str(tmp_path / "failure.log"),
            "OCI_STUB_UNSAFE_LOG": str(tmp_path / "unsafe.log"),
            "ANSIBLE_ROLES_PATH": os.environ["ANSIBLE_ROLES_PATH"],
            "TMPDIR": str(tmp_path),
        }
        if fail == "/health":
            oci_http.fail_health = True
        elif fail:
            environment["OCI_STUB_FAIL"] = fail
            if fail_owner:
                environment["OCI_STUB_FAIL_OWNER"] = fail_owner
        if fail_also:
            environment["OCI_STUB_FAIL_ALSO"] = fail_also
        base_url = "http://localhost"
        extra_vars = {
            "oci_fixture_socket": oci_http.server_address,
            "oci_app_upgrade_backup_storage": "archive",
            "pve_ha_enabled": True,
            "pve_ha_config_host": PROXMOX_HOST,
            "containers_from_tofu": {
                "guest": {
                    "ansible_pct_vmid": 123,
                    "node": "node-a",
                    "datastore": "local-zfs",
                    "ha_replication_target": "node-b",
                    "tags": ["ha-managed"],
                }
            },
            "cluster_nodes_from_tofu": {"node-a": {}, "node-b": {}},
            "ansible_virtualization_type": "kvm",
            "oci_app_upgrade_ntfy_url": f"{base_url}/notify",
            "oci_app_upgrades": [
                {
                    "vmid": 123,
                    "image": "ghcr.io/example/app:1.2.3",
                    "template": "local:vztmpl/debian-12-standard_12.8-1_amd64.tar.zst",
                    "current_template": "local:vztmpl/debian-12-standard_12.7-1_amd64.tar.zst",
                    "health_url": f"{base_url}/health",
                }
            ],
        }
        if dry_run is not None:
            extra_vars["oci_app_upgrade_dry_run"] = dry_run
        extra_vars.update({"oci_app_upgrade_health_retries": 1, "oci_app_upgrade_health_delay": 0})
        if request:
            extra_vars["oci_app_upgrades"][0].update(request)
        if overrides:
            extra_vars.update(overrides)
        if response:
            for key, value in response.items():
                environment[f"OCI_{key}"] = json.dumps(value) if not isinstance(value, str) else value

        return subprocess.run(
            [
                "ansible-playbook",
                "tests/oci_app_upgrade_fixture.yml",
                *(["--check"] if check else []),
                "-i",
                str(inventory_path),
                "-e",
                json.dumps(extra_vars),
            ],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=180,
        )

    return run


def assert_ordered_calls(logged_argv: list[list[str]], expected: list[tuple[str, ...]]) -> None:
    position = 0
    for call in expected:
        position = next(
            (index for index in range(position, len(logged_argv)) if tuple(logged_argv[index][: len(call)]) == call),
            -1,
        )
        assert position >= 0, f"missing or out-of-order call {call}: {logged_argv}"
        position += 1


def assert_no_volume_destruction(oci_command_log: Path, logged_argv: list[list[str]]) -> None:
    unsafe_log = oci_command_log.with_name("unsafe.log")
    assert not unsafe_log.read_text(encoding="utf-8"), unsafe_log.read_text(encoding="utf-8")
    volume_deletes = [argv for argv in logged_argv if tuple(argv[:2]) in {("pct", "destroy-volume"), ("pvesm", "free")}]
    assert not volume_deletes, f"volume deletion commands reached stubs: {volume_deletes}"

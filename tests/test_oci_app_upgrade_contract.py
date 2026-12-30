"""Contract checks for the oci_app_upgrade role and playbook.

Reads the role's own YAML and asserts the order of destructive steps, the
guards around them, and the rescue behaviour. Nothing runs against a node.
"""

import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles" / "oci_app_upgrade"
TASKS = ROLE / "tasks"
PLAYBOOK = ROOT / "tests" / "oci_app_upgrade_fixture.yml"


def _tasks(name: str) -> list:
    return yaml.safe_load((TASKS / name).read_text(encoding="utf-8"))


def _role_text() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(ROLE.rglob("*")) if p.is_file())


def _subsequence_in_order(tasks: list, tokens: list) -> None:
    """Assert each token appears in some task, in the given order, greedily."""
    position = 0
    for token in tokens:
        found = None
        for index in range(position, len(tasks)):
            if token in repr(tasks[index]):
                found = index
                break
        assert found is not None, f"no task after position {position} mentions {token!r}"
        position = found + 1


def test_dry_run_is_the_default() -> None:
    defaults = yaml.safe_load((ROLE / "defaults" / "main.yml").read_text(encoding="utf-8"))
    assert defaults["oci_app_upgrade_dry_run"] is True


def test_apply_is_gated_on_explicit_opt_out_and_not_check_mode() -> None:
    upgrade_one = _tasks("upgrade_one.yml")
    apply_task = next(t for t in upgrade_one if t.get("name", "").startswith("Replace the image"))
    when = apply_task["when"]
    assert "not (oci_app_upgrade_dry_run | bool)" in when
    assert "not ansible_check_mode" in when


def test_destructive_steps_run_in_the_procedure_order() -> None:
    swap = _tasks("swap_template.yml")
    _subsequence_in_order(
        swap,
        [
            "ha-manager",
            "pvesr",
            "pct shutdown",
            "'move-volume'",
            "--purge",
            "build_create_argv.yml",
            "oci_app_upgrade_create_argv",
            "'move-volume'",
            "pct destroy {{ oci_app_upgrade_holder_vmid | string }}",
            "pct start",
            "restore_ha.yml",
        ],
    )


def test_the_ha_entry_is_restored_only_after_the_start() -> None:
    swap = _tasks("swap_template.yml")
    start = next(i for i, t in enumerate(swap) if "pct start" in repr(t))
    restore = next(i for i, t in enumerate(swap) if "restore_ha.yml" in repr(t))
    assert start < restore


def test_every_ct_destroy_purges_and_follows_the_volume_move() -> None:
    text = (TASKS / "swap_template.yml").read_text(encoding="utf-8")
    ct_destroys = re.findall(r"pct destroy \{\{ oci_app_upgrade_vmid \}\}[^\n]*", text)
    assert ct_destroys, "the swap destroys the CT"
    assert all("--purge" in line for line in ct_destroys)


def test_holder_is_destroyed_only_after_an_empty_check() -> None:
    swap = _tasks("swap_template.yml")
    guard = next(i for i, t in enumerate(swap) if "Require the holder to own no mpN or unusedN volume" in t.get("name", ""))
    destroy = next(i for i, t in enumerate(swap) if "pct destroy {{ oci_app_upgrade_holder_vmid" in repr(t))
    assert guard < destroy
    assert "oci_app_upgrade_holder_mp_keys | length == 0" in repr(swap[guard])
    assert "oci_app_upgrade_holder_unused_keys | length == 0" in repr(swap[guard])


def test_no_volume_is_detached_to_unused_or_restored_from_archive() -> None:
    text = _role_text()
    assert not re.search(r"pct set[^\n]*--delete", text), "a volume must never be detached with pct set --delete"
    assert "pct restore" not in text, "the rescue must not restore from the archive"


def test_the_archive_is_taken_only_in_apply() -> None:
    vzdump_command = re.compile(r"(?:command:\s*vzdump|^\s*-\s*vzdump\s*$)", re.MULTILINE)
    assert vzdump_command.search((TASKS / "apply.yml").read_text(encoding="utf-8"))
    for name in ("swap_template.yml", "recover.yml", "notify.yml", "read_state.yml", "preflight.yml"):
        assert not vzdump_command.search((TASKS / name).read_text(encoding="utf-8")), name


def test_rescue_posts_the_notice_before_recovering() -> None:
    apply_tasks = _tasks("apply.yml")
    block = next(t for t in apply_tasks if "block" in t)
    rescue = block["rescue"]
    tasks = [inner for t in rescue for inner in (t.get("block") or [t])]
    includes = [t["ansible.builtin.include_tasks"] for t in tasks if "ansible.builtin.include_tasks" in t]
    assert includes.index("notify.yml") < includes.index("recover.yml")


def test_rescue_rebuilds_from_the_previous_template() -> None:
    recover = (TASKS / "recover.yml").read_text(encoding="utf-8")
    assert "oci_app_upgrade_item.current_template" in recover


def test_notice_requires_a_caller_topic() -> None:
    defaults = yaml.safe_load((ROLE / "defaults" / "main.yml").read_text(encoding="utf-8"))
    assert defaults["oci_app_upgrade_ntfy_url"] == ""


def test_health_window_is_ten_minutes() -> None:
    defaults = yaml.safe_load((ROLE / "defaults" / "main.yml").read_text(encoding="utf-8"))
    assert defaults["oci_app_upgrade_health_retries"] * defaults["oci_app_upgrade_health_delay"] == 600


def test_playbook_is_serial_and_stops_on_the_first_failure() -> None:
    plays = yaml.safe_load(PLAYBOOK.read_text(encoding="utf-8"))
    upgrade = next(p for p in plays if p.get("hosts") == "proxmox")
    assert upgrade["serial"] == 1
    assert upgrade["max_fail_percentage"] == 0
    assert upgrade["roles"][0]["role"] == "oci_app_upgrade"


def test_restore_uses_the_existing_pve_ha_tasks() -> None:
    restore = (TASKS / "restore_ha.yml").read_text(encoding="utf-8")
    for task_file in ("tier0_resources", "replication_jobs", "replication_apply"):
        assert f"tasks_from: {task_file}" in restore


@pytest.mark.parametrize(("live_target", "refused"), [("node-b", False), ("node-c", True)])
def test_preflight_compares_live_replication_ids_after_adoption(tmp_path, live_target, refused) -> None:
    verify = next(t for t in _tasks("preflight.yml") if t.get("name", "").startswith("Verify recovery declarations"))
    names = [task["name"] for task in verify["block"]]
    assert names[1:3] == [
        "Read the live replication jobs before choosing ids",
        "Give each declared replication job the id of its live job",
    ]
    comparison = verify["block"][3]
    play = {
        "hosts": "localhost",
        "gather_facts": False,
        "vars": {
            "pve_ha_replication_jobs": [
                {"vmid": 123, "id": "123-0", "node": "node-a", "target": "node-b", "enabled": True}
            ],
            "pve_ha_replication_live_raw": {"stdout": json.dumps([{"id": "123-1", "target": live_target}])},
            "pve_ha_replication_suspended_targets": [],
            "pve_ha_config_host": "localhost",
            "oci_app_upgrade_repl_ids": ["123-1"],
            "oci_app_upgrade_this_node": "node-a",
            "oci_app_upgrade_ct_ha_managed": False,
        },
        "tasks": [
            {"ansible.builtin.include_tasks": str(ROOT / "roles/pve_ha/tasks/replication_job_adoption.yml")},
            comparison,
        ],
    }
    path = tmp_path / "preflight.yml"
    path.write_text(yaml.safe_dump([play]), encoding="utf-8")
    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", "-c", "local", str(path)],
        capture_output=True, text=True, check=False, timeout=90, cwd=ROOT,
    )
    assert ("cannot restore all current resources" in result.stdout) == refused, result.stdout + result.stderr
    assert (result.returncode != 0) == refused, result.stdout + result.stderr


def test_no_literal_addresses_in_committed_text() -> None:
    address = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
    assert not address.search(_role_text())
    assert not address.search(PLAYBOOK.read_text(encoding="utf-8"))


def test_swap_and_rescue_refuse_unsafe_live_state(tmp_path):
    """Run each destructive boundary with bad evidence, without executing a destructive command."""
    tasks = _tasks("swap_template.yml") + _tasks("recover.yml")
    variables = {
        "vmid": 123,
        "shutdown_timeout": 120,
        "ct_exists": True,
        "destroy_started": False,
        "holder_created": True,
        "holder_exists": True,
        "ct_status": "stopped",
        "ct_ha_managed": False,
        "repl_ids": [],
        "ct_mp_keys": [],
        "holder_mp_keys": [],
        "ct_unused_keys": [],
        "holder_unused_keys": [],
        "recorded_mp_keys": ["mp0"],
        "recorded_config": {"mp0": "local:data,backup=1"},
        "holder_config": {"mp0": "local:data,backup=0"},
        "ct_config": {"mp0": "local:data,backup=0"},
    }
    guard_cases = {
        "Refuse an unexpected holder": [{"holder_created": False}],
        "Keep a holder": [{"holder_created": False}],
        "Require the CT stopped": [{"ct_status": "running"}],
        "Require every recorded mpN": [{}, {"ct_mp_keys": ["mp0"], "holder_mp_keys": ["mp0"]}],
        "Require the CT to hold no mpN": [{}, {"ct_mp_keys": ["mp0"], "holder_mp_keys": ["mp0"]}],
        "Require each moved volume": [{}],
        "Require the CT to be free": [
            {"ct_mp_keys": ["mp0"]},
            {"ct_unused_keys": ["unused0"]},
            {"ct_ha_managed": True},
            {"repl_ids": ["123-0"]},
            {"ct_config": {"protection": 1}},
            {"ct_status": "running"},
        ],
        "Require the holder to hold every": [{}],
        "Require the CT to hold every": [{}, {"ct_mp_keys": ["mp0"], "holder_mp_keys": ["mp0"]}],
        "Require each restored volume": [{}],
        "Require the holder to own no mpN": [{"holder_mp_keys": ["mp0"]}, {"holder_unused_keys": ["unused0"]}],
        "Require the holder to own no volume": [{"holder_mp_keys": ["mp0"]}, {"holder_unused_keys": ["unused0"]}],
    }
    blocks = []
    for prefix, cases in guard_cases.items():
        (guard,) = [task for task in tasks if task["name"].startswith(prefix)]
        assert "ansible.builtin.assert" in guard
        for case in cases:
            blocks.append(
                {
                    "vars": {f"oci_app_upgrade_{key}": value for key, value in {**variables, **case}.items()},
                    "block": [guard, {"ansible.builtin.fail": {"msg": "Accepted unsafe state"}}],
                    "rescue": [
                        {
                            "ansible.builtin.assert": {
                                "that": [
                                    "ansible_failed_task.action == 'ansible.builtin.assert'",
                                    "ansible_failed_result.evaluated_to | default(true) is false or "
                                    "(ansible_failed_result.results | default([]) | selectattr('evaluated_to', 'defined') "
                                    "| selectattr('evaluated_to', 'false') | list | length) > 0",
                                ]
                            }
                        }
                    ],
                }
            )
    path = tmp_path / "guards.yml"
    path.write_text(yaml.safe_dump([{"hosts": "localhost", "gather_facts": False, "tasks": blocks}]), encoding="utf-8")
    result = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", "-c", "local", str(path)],
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"rescued={len(blocks)}" in result.stdout

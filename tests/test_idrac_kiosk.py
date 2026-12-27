"""Evaluate kiosk page, firmware and physical-host gates without managing a machine."""

from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROLE = Path(__file__).resolve().parents[1] / "roles/idrac_kiosk"
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yml").read_text(encoding="utf-8"))
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
HANDLERS = yaml.safe_load((ROLE / "handlers/main.yml").read_text(encoding="utf-8"))


def task(prefix):
    return next(entry for entry in TASKS + HANDLERS if entry["name"].startswith(prefix))


def permits(conditions, **variables):
    templar = Templar(loader=DataLoader(), variables=variables)
    if isinstance(conditions, str):
        conditions = [conditions]
    return all(templar.evaluate_conditional(trust_as_template(expr)) for expr in conditions)


@pytest.mark.parametrize("url,viewers,allowed", [
    ("file:///opt/example/index.html", [], False),
    ("file:///opt/example/index.html", [{"label": "Example", "url": "https://host.example.com"}], True),
    ("https://host.example.com", [], True),
    ("", [], False),
])
def test_page_selection(url, viewers, allowed):
    assert DEFAULTS["idrac_kiosk_enabled"] is False
    assert DEFAULTS["idrac_kiosk_consoles"] == []
    variables = dict(idrac_kiosk_enabled=True, idrac_kiosk_data_dir="/opt/example", idrac_kiosk_consoles=viewers, idrac_kiosk_url=url)
    assert permits(task("Require a kiosk URL")["ansible.builtin.assert"]["that"], **variables) is allowed
    assert permits(task("Deploy the kiosk landing")["when"], **variables) is bool(viewers)
    assert permits(task("Deploy the kiosk systemd")["when"], **variables)


@pytest.mark.parametrize("label,url,valid", [("", "https://host.example.com", False), ("Example", " ", False), ("Example", "https://host.example.com", True)])
def test_each_console_needs_a_label_and_url(label, url, valid):
    assert permits(task("Require a label")["ansible.builtin.assert"]["that"], item={"label": label, "url": url}) is valid


@pytest.mark.parametrize("available,rc,installed,install", [
    ("Candidate: (none)", 0, "", False),
    ("", 1, "", False),
    ("Candidate: 1", 0, "install ok installed", False),
    ("Candidate: 1", 0, "", True),
])
def test_firmware_requires_a_candidate_and_no_conflicting_package(available, rc, installed, install):
    variables = {
        "idrac_kiosk_enabled": True,
        "idrac_kiosk_amd_fw_policy": {"rc": rc, "stdout": available},
        "idrac_kiosk_pve_firmware": {"stdout": installed},
    }
    assert permits(task("Install AMD GPU firmware")["when"], **variables) is install
    assert permits(task("Warn when firmware")["when"], **variables) is (rc != 0 or "(none)" in available)


@pytest.mark.parametrize("manager,kind,role,physical", [
    ("systemd", "NA", "NA", True),
    ("systemd", "kvm", "host", True),
    ("systemd", "kvm", "guest", False),
    ("other", "NA", "NA", False),
])
def test_service_and_cleanup_only_on_physical_systemd_hosts(manager, kind, role, physical):
    facts = {"service_mgr": manager, "virtualization_type": kind, "virtualization_role": role}
    for enabled in (True, False):
        variables = {"ansible_facts": facts, "idrac_kiosk_enabled": enabled}
        assert permits(task("Enable and start the kiosk")["when"], **variables) is (physical and enabled)
        assert permits(task("Ensure the kiosk service")["when"], **variables) is (physical and not enabled)
        assert permits(task("Restore the default")["when"], **variables) is (physical and not enabled)
        assert permits(task("Ignore the power key")["when"], **variables) is enabled
    assert permits(task("Restart idrac-kiosk")["when"], ansible_facts=facts) is physical
    assert permits(task("Reload logind")["when"], ansible_facts=facts) is (manager == "systemd")


def test_power_key_override_and_cleanup():
    power = task("Ignore the power key")
    restore = task("Restore the default")
    assert power["notify"] == restore["notify"] == task("Reload logind")["name"]
    assert {"HandlePowerKey=ignore", "HandlePowerKeyLongPress=ignore"} <= set(power["ansible.builtin.copy"]["content"].splitlines())
    assert restore["ansible.builtin.file"] == {"path": power["ansible.builtin.copy"]["dest"], "state": "absent"}
    assert task("Ensure the kiosk service")["ansible.builtin.systemd_service"] == {"name": "idrac-kiosk", "enabled": False, "state": "stopped"}


def test_service_opens_the_custom_url_with_bounded_restarts():
    template = (ROLE / "templates/idrac-kiosk.service.j2").read_text(encoding="utf-8")
    variables = dict(DEFAULTS, idrac_kiosk_url="https://host.example.com")
    unit = Templar(loader=DataLoader(), variables=variables).template(trust_as_template(template)).splitlines()
    assert {"StartLimitIntervalSec=300", "StartLimitBurst=3", "Restart=on-failure", "RestartSec=10", "User=kiosk"} <= set(unit)
    assert next(line for line in unit if line.startswith("ExecStart=")).endswith("--app=https://host.example.com")

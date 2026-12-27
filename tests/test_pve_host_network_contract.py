"""Verify the pinned link, bridge and staging contract without touching network files."""

import shlex
import subprocess
from pathlib import Path

import pytest
import yaml
from ansible.plugins.filter.core import to_bool
from jinja2 import Environment, FileSystemLoader, StrictUndefined


ROLE = Path(__file__).resolve().parents[1] / "roles/pve_host_network"


@pytest.mark.parametrize("vlan_aware", [True, False])
def test_link_and_bridge_use_one_pinned_uplink(vlan_aware):
    templates = Environment(loader=FileSystemLoader(ROLE / "templates"), undefined=StrictUndefined)
    templates.filters["bool"] = to_bool
    values = dict(
        ansible_managed="fixture",
        pve_host_network_uplink="nic7",
        pve_host_network_uplink_mac=":".join(["02"] * 6),
        pve_host_network_bridge="bridge",
        pve_host_network_address_resolved="management/24",
        pve_host_network_gateway_resolved="router",
        pve_host_network_vlan_aware=vlan_aware,
        pve_host_network_vids="10-20",
    )
    link = templates.get_template("uplink.link.j2").render(values)
    bridge = templates.get_template("interfaces.j2").render(values)
    assert f"[Match]\nMACAddress={values['pve_host_network_uplink_mac']}\nType=ether" in link
    assert "[Link]\nName=nic7" in link
    assert "iface nic7 inet manual" in bridge
    assert "iface bridge inet static\n    address management/24\n    gateway router\n    bridge-ports nic7\n" in bridge
    assert ("bridge-vlan-aware yes" in bridge) == vlan_aware
    assert ("bridge-vids 10-20" in bridge) == vlan_aware
    assert "source /etc/network/interfaces.d/*" in bridge


def test_enforcement_guards_then_writes_both_files_without_reloading(tmp_path):
    tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
    handlers = yaml.safe_load((ROLE / "handlers/main.yml").read_text(encoding="utf-8"))
    validation, staging = [task for task in tasks if "block" in task]
    assert validation["when"] == staging["when"] == "pve_host_network_enforce | bool"
    assert "ansible.builtin.assert" in validation["block"][0]
    assert "ansible.builtin.assert" in validation["block"][-1]
    assert all("ansible.builtin.template" not in task and "ansible.builtin.file" not in task for task in tasks[:tasks.index(validation)])
    link, bridge = [task for task in staging["block"] if "ansible.builtin.template" in task]
    assert link["ansible.builtin.template"]["dest"] == "/usr/local/lib/systemd/network/10-pve-host-uplink.link"
    assert link["notify"] == handlers[0]["name"]
    assert handlers[0]["ansible.builtin.command"]["cmd"] == "update-initramfs -u -k all"
    assert bridge["ansible.builtin.template"]["dest"] == "/etc/network/interfaces"
    assert bridge["ansible.builtin.template"]["backup"] is True
    candidate = tmp_path / "interfaces"
    validator = shlex.split(bridge["ansible.builtin.template"]["validate"] % candidate)
    candidate.write_text("iface bridge inet static\n", encoding="utf-8")
    assert subprocess.run(validator, check=False).returncode == 1
    candidate.write_text("iface bridge inet static\n    address management/24\n", encoding="utf-8")
    subprocess.run(validator, check=True)
    operations = yaml.safe_dump(tasks + handlers)
    assert "ifreload" not in operations
    assert "ansible.builtin.reboot" not in operations

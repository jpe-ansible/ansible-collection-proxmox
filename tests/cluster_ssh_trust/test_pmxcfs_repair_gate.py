"""Exercise cluster trust decisions with slurp and command results."""

from base64 import b64encode
from pathlib import Path

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROLE = Path(__file__).resolve().parents[2] / "roles/cluster_ssh_trust"
TASKS = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
KEY = "ssh-rsa fixture"


def task(prefix):
    return next(entry for entry in TASKS if entry["name"].startswith(prefix))


def evaluate(condition, **variables):
    return Templar(loader=DataLoader(), variables=variables).template(trust_as_template("{{ " + condition + " }}"))


@pytest.mark.parametrize(("shared", "present"), [(KEY + " peer", True), ("ssh-ed25519 other", False), ("", False)])
def test_repair_and_readback(shared, present):
    variables = {
        "cluster_ssh_trust_id_rsa_pub": {"content": b64encode((KEY + " local").encode()).decode()},
        "cluster_ssh_trust_shared_authorized_keys": {"content": b64encode(shared.encode()).decode()},
    }
    expression = task("Determine whether")["ansible.builtin.set_fact"]["cluster_ssh_trust_pubkey_present"]
    result = Templar(loader=DataLoader(), variables=variables).template(trust_as_template(expression))
    assert result is present
    assert evaluate(task("Repair the shared")["when"][-1], cluster_ssh_trust_pubkey_present=result) is not present
    assert evaluate(task("Assert this node")["ansible.builtin.assert"]["that"][0], **variables) is present


def test_repair_restarts_both_services_before_certificate_check():
    repair = task("Repair the shared")
    assert repair["ansible.builtin.command"]["cmd"] == "pvecm updatecerts --force"
    handlers = yaml.safe_load((ROLE / "handlers/main.yml").read_text(encoding="utf-8"))
    handler = next(entry for entry in handlers if entry["name"] == repair["notify"])
    assert handler["ansible.builtin.systemd_service"]["state"] == "restarted"
    assert set(handler["loop"]) == {"pveproxy", "pvedaemon"}
    flush = next(entry for entry in TASKS if entry.get("ansible.builtin.meta") == "flush_handlers")
    assert TASKS.index(repair) < TASKS.index(flush) < TASKS.index(task("Read pveproxy"))


@pytest.mark.parametrize(("count", "status", "changed"), [(0, "UNCHANGED", False), (1, "CHANGED", True)])
def test_scan_requires_keys_and_reports_changes_exactly(count, status, changed):
    seed = {"stdout_lines": [f"RESOLVED={count}/2", status]}
    assert evaluate(task("Seed cluster")["changed_when"], cluster_ssh_trust_seed=seed) is changed
    gate = task("Assert at least")
    templar = Templar(loader=DataLoader(), variables={"cluster_ssh_trust_seed": seed})
    scanned = templar.template(trust_as_template(gate["vars"]["scanned_count"]))
    assert evaluate(gate["ansible.builtin.assert"]["that"][0], scanned_count=scanned) is (count > 0)


@pytest.mark.parametrize(("targets", "allowed"), [([], False), ([""], False), (["-x"], False), (["host.example.com"], True)])
def test_scan_targets(targets, allowed):
    variables = {"cluster_ssh_trust_peers": ["host.example.com"], "cluster_ssh_trust_scan_targets": targets}
    assert all(evaluate(expr, **variables) for expr in task("Require peer")["ansible.builtin.assert"]["that"]) is allowed


@pytest.mark.parametrize("healthy", [True, False])
def test_certificate_and_address_proof(healthy):
    assert evaluate(
        task("Assert pveproxy")["ansible.builtin.assert"]["that"][0],
        cluster_ssh_trust_pinned_cert={"stdout": "current"},
        cluster_ssh_trust_served_cert={"stdout": "current" if healthy else "stale"},
    ) is healthy
    assert evaluate(task("Assert every peer")["ansible.builtin.assert"]["that"][0], item={"rc": 0 if healthy else 1}) is healthy

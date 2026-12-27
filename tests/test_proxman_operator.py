"""Exercise the role's real gates and resume conditions without a cluster."""

import json
from pathlib import Path
import unittest

import pytest
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = yaml.safe_load((ROOT / "roles/pve_proxman_operator/tasks/main.yml").read_text(encoding="utf-8"))


def task(name):
    return next(t for t in TASKS if t["name"] == name)


def evaluate(expression, **variables):
    templar = Templar(loader=DataLoader(), variables=variables)
    return templar.template(trust_as_template("{{ " + expression + " }}"))


class OperatorProvisioning(unittest.TestCase):
    def test_capabilities_gate_accepts_both_native_response_shapes(self):
        block = task("Preflight and retain the credential on the controller")["block"]
        gate = next(t for t in block if t["name"] == "Require the complete exact-path publication grant")
        expression = gate["ansible.builtin.assert"]["that"][0]
        path = "secret/data/record"
        for capabilities, allowed in [(["read", "create", "update"], True), (["read"], False), (["deny"], False)]:
            for body in [{path: capabilities}, {"data": {path: capabilities}}]:
                with self.subTest(body=body):
                    granted = evaluate(
                        expression,
                        pve_proxman_operator_capabilities={"data": body},
                        pve_proxman_operator_mount="secret",
                        pve_proxman_operator_path="record",
                    )
                    self.assertEqual(granted, allowed)

    def test_denied_and_server_failures_cannot_generate(self):
        block = task("Preflight and retain the credential on the controller")["block"]
        gate = next(t for t in block if t["name"] == "Reject denied or unavailable reads")
        expression = gate["ansible.builtin.assert"]["that"][0]
        for message, allowed in [
            ("Invalid or missing path ['new'] with secret version 'latest'.", True),
            ("Forbidden: Permission Denied", False),
            ("Internal Server Error", False),
        ]:
            with self.subTest(message=message):
                self.assertEqual(evaluate(expression, pve_proxman_operator_existing={"msg": message}), allowed)
        self.assertTrue(evaluate(expression, pve_proxman_operator_existing={"secret": {}}))

    def test_enabled_identity_never_resets_password(self):
        expressions = task("Initialize the disabled operator password without command-line exposure")["when"]
        condition = expressions[1]
        for users, expected in [([], True), ([{"enable": 0}], True), ([{"enable": 1}], False)]:
            self.assertEqual(evaluate(condition, pve_proxman_operator_user=users), expected)

    def test_existing_unknown_credential_cannot_be_replaced(self):
        expression = task("Refuse to replace an existing identity whose credential is unknown")["ansible.builtin.assert"]["that"][0]
        self.assertFalse(evaluate(expression, pve_proxman_operator_user=[{"enable": 1}], pve_proxman_operator_existing={}))
        self.assertTrue(evaluate(expression, pve_proxman_operator_user=[], pve_proxman_operator_existing={}))

    def test_publication_is_create_only_and_precedes_cluster_mutations(self):
        publication = task("Publish a new credential before cluster mutation using create-only CAS")
        self.assertEqual(publication["community.hashi_vault.vault_kv2_write"]["cas"], 0)
        self.assertIn("'/dev/null'", publication["community.hashi_vault.vault_kv2_write"]["data"]["password"])
        self.assertLess(TASKS.index(publication), TASKS.index(task("Create the dedicated group")))
        initialize = task("Initialize the disabled operator password without command-line exposure")
        self.assertLess(TASKS.index(initialize), TASKS.index(task("Enable the initialized operator")))
        self.assertTrue(publication["no_log"])
        self.assertFalse(evaluate(publication["when"], pve_proxman_operator_existing={"secret": {}}))
        self.assertTrue(initialize["no_log"])
        self.assertNotIn("password", " ".join(initialize["ansible.builtin.command"]["argv"]))

    def test_only_declared_privileges_are_present(self):
        defaults = yaml.safe_load((ROOT / "roles/pve_proxman_operator/defaults/main.yml").read_text(encoding="utf-8"))
        roles = defaults["pve_proxman_operator_roles"]
        self.assertEqual({r["path"] for r in roles}, {"/", "/vms"})
        self.assertEqual({p for r in roles for p in r["privileges"]}, {"Sys.Audit", "Datastore.Audit", "Pool.Audit", "VM.Audit", "VM.PowerMgmt", "VM.Console"})

    def test_role_and_acl_convergence_are_idempotent(self):
        roles = yaml.safe_load((ROOT / "roles/pve_proxman_operator/tasks/role.yml").read_text(encoding="utf-8"))
        role = {"name": "ExampleGuest", "path": "/vms", "privileges": ["VM.Console", "VM.Audit"]}
        condition = next(t for t in roles if t["name"] == "Reconcile only the declared privileges")["when"]
        self.assertFalse(evaluate(condition, pve_proxman_operator_role=role, pve_proxman_operator_existing_role=[{"privs": "VM.Audit,VM.Console"}]))
        self.assertTrue(evaluate(condition, pve_proxman_operator_role=role, pve_proxman_operator_existing_role=[{"privs": "VM.Audit,Sys.Console"}]))
        acl_condition = next(t for t in roles if t["name"] == "Grant the role at its bounded path")["when"]
        existing = '[{"type":"group","ugid":"example","path":"/vms","roleid":"ExampleGuest","propagate":1}]'
        for current, change in [(existing, False), ("[]", True), (existing.replace("/vms", "/"), True)]:
            self.assertEqual(evaluate(
                acl_condition, pve_proxman_operator_role=role, pve_proxman_operator_group="example",
                pve_proxman_operator_acls={"stdout": current},
            ), change)


def permits(gate, **variables):
    return all(evaluate(condition, **variables) for condition in gate["ansible.builtin.assert"]["that"])


@pytest.mark.parametrize("invalid", [
    {"ansible_play_hosts_all": ["first", "second"]},
    {"inventory_hostname": "other"},
    {"pve_proxman_operator_provision_node": ""},
    {"pve_proxman_operator_username": "operator@pam"},
    {"pve_proxman_operator_group": "invalid group"},
    {"pve_proxman_operator_bao_url": "http://host.example.com"},
    {"pve_proxman_operator_bao_token": ""},
    {"pve_proxman_operator_mount": ""},
    {"pve_proxman_operator_path": " "},
    {"pve_proxman_operator_policy": ""},
    {"pve_proxman_operator_policy": "root"},
    {"pve_proxman_operator_roles": []},
])
def test_only_the_selected_writer_with_complete_inputs_can_provision(invalid):
    variables = {
        "ansible_play_hosts_all": ["host.example.com"],
        "inventory_hostname": "host.example.com",
        "pve_proxman_operator_provision_node": "host.example.com",
        "pve_proxman_operator_username": "operator@pve",
        "pve_proxman_operator_group": "example",
        "pve_proxman_operator_bao_url": "https://host.example.com",
        "pve_proxman_operator_bao_token": "fixture",
        "pve_proxman_operator_mount": "secret",
        "pve_proxman_operator_path": "record",
        "pve_proxman_operator_policy": "publisher",
        "pve_proxman_operator_roles": [{"name": "Example"}],
    }
    assert permits(TASKS[0], **variables)
    assert not permits(TASKS[0], **(variables | invalid))


@pytest.mark.parametrize("invalid", [{"name": ""}, {"path": "relative"}, {"privileges": []}, {"privileges": [" "]}])
def test_refuse_incomplete_role_definitions(invalid):
    role = {"name": "Example", "path": "/", "privileges": ["Sys.Audit"]}
    guard = task("Require complete role definitions before provisioning")
    assert permits(guard, item=role)
    assert not permits(guard, item=role | invalid)


@pytest.mark.parametrize("policies,allowed", [(["publisher"], True), (["other"], False), (["publisher", "root"], False)])
def test_identity_requires_the_named_policy_and_excludes_root(policies, allowed):
    preflight = task("Preflight and retain the credential on the controller")
    gate = next(entry for entry in preflight["block"] if "ansible.builtin.assert" in entry)
    assert permits(
        gate,
        pve_proxman_operator_policy="publisher",
        pve_proxman_operator_identity={"data": {"data": {"policies": policies}}},
    ) is allowed


@pytest.mark.parametrize("user,length,allowed", [("operator@pve", 24, True), ("operator@pve", 23, False), ("other@pve", 24, False)])
def test_retained_credential_must_match(user, length, allowed):
    assert permits(
        task("Refuse to replace an existing identity whose credential is unknown"),
        pve_proxman_operator_user=[{"enable": 1}],
        pve_proxman_operator_username="operator@pve",
        pve_proxman_operator_existing={"secret": {"username": user, "password": "x" * length}},
    ) is allowed


@pytest.mark.parametrize("groups,acl,allowed", [
    ("example", {"type": "group", "ugid": "example", "roleid": "Observe"}, True),
    ("example,extra", {}, False),
    ("example", {"type": "user", "ugid": "operator@pve"}, False),
    ("example", {"type": "group", "ugid": "example", "roleid": "Extra"}, False),
])
def test_refuse_other_memberships_direct_access_and_unexpected_grants(groups, acl, allowed):
    assert permits(
        task("Reject existing access outside the dedicated operator contract"),
        pve_proxman_operator_group="example",
        pve_proxman_operator_username="operator@pve",
        pve_proxman_operator_user=[{"groups": groups}],
        pve_proxman_operator_roles=[{"name": "Observe"}],
        pve_proxman_operator_preflight_acls={"stdout": json.dumps([acl])},
    ) is allowed

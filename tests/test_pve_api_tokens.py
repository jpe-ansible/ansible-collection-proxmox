"""Exercise pve_api_tokens' mint decision and read gate without a cluster."""

import json
from pathlib import Path
import unittest

import pytest
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = yaml.safe_load((ROOT / "roles/pve_api_tokens/tasks/token.yml").read_text(encoding="utf-8"))
MAIN_TASKS = yaml.safe_load((ROOT / "roles/pve_api_tokens/tasks/main.yml").read_text(encoding="utf-8"))
DEFAULTS = yaml.safe_load((ROOT / "roles/pve_api_tokens/defaults/main.yml").read_text(encoding="utf-8"))
WRITER = MAIN_TASKS[1]["block"]
TOKEN_ID = "reader@pve!ro"


def task(name, tasks=TASKS):
    return next(t for t in tasks if t["name"].startswith(name))


def evaluate(expression, **variables):
    templar = Templar(loader=DataLoader(), variables=variables)
    return templar.template(trust_as_template(expression))


def mint(bucket, existing):
    decide = task("Decide whether")
    variables = {
        "pve_api_tokens_stored": {"secret": bucket} if bucket is not None else {"msg": "Invalid or missing path"},
        "pve_api_tokens_tokens": {"rc": 0, "stdout": json.dumps([{"tokenid": t} for t in existing])},
        "pve_api_tokens_token_name": "ro",
        "pve_api_tokens_id": TOKEN_ID,
        "pve_api_tokens_id_field": "reader_token_id",
        "pve_api_tokens_secret_field": "reader_token_secret",
    }
    for name, expression in decide["vars"].items():
        variables[name] = evaluate(expression, **variables)
    return evaluate(decide["ansible.builtin.set_fact"]["pve_api_tokens_mint"], **variables)


class MintDecision(unittest.TestCase):
    def test_published_and_present_is_left_alone(self):
        bucket = {"reader_token_id": TOKEN_ID, "reader_token_secret": "s"}
        self.assertFalse(mint(bucket, ["ro"]))

    def test_every_gap_mints(self):
        published = {"reader_token_id": TOKEN_ID, "reader_token_secret": "s"}
        for label, bucket, existing in [
            ("missing path", None, []),
            ("bucket without the fields", {"reader_admin_password": "x"}, ["ro"]),
            ("empty secret", {**published, "reader_token_secret": ""}, ["ro"]),
            ("different token id", {**published, "reader_token_id": "other@pam!x"}, ["ro"]),
            ("token removed from the cluster", published, []),
        ]:
            with self.subTest(label):
                self.assertTrue(mint(bucket, existing))


def permits(gate, **variables):
    return all(evaluate("{{ " + expr + " }}", **variables) for expr in gate["ansible.builtin.assert"]["that"])


@pytest.mark.parametrize("writer", ["", "absent", "host.example.com"])
def test_only_a_selected_writer_can_act(writer):
    variables = {"pve_api_tokens_config_host": writer, "ansible_play_hosts_all": ["host.example.com"]}
    assert permits(MAIN_TASKS[0], **variables) is (writer == "host.example.com")
    condition = MAIN_TASKS[1]["when"][0]
    assert not evaluate("{{ " + condition + " }}", inventory_hostname="other", **variables)


@pytest.mark.parametrize("field", ["bao_addr", "bao_token", "kv_mount", "consumers", "role", "realm", "token_name"])
def test_writer_requires_complete_inputs(field):
    variables = dict(DEFAULTS, pve_api_tokens_bao_addr="https://host.example.com", pve_api_tokens_bao_token="fixture", pve_api_tokens_consumers=[{}])
    guard = task("Assert the converge", WRITER)
    assert permits(guard, **variables)
    variables["pve_api_tokens_" + field] = [] if field == "consumers" else ""
    assert not permits(guard, **variables)


@pytest.mark.parametrize("invalid", [{"app": ""}, {"path": " "}, {"field_prefix": ""}, {"certificate_field": ""}, {"certificate_field": "reader_token_secret"}])
def test_consumer_requires_distinct_nonempty_fields(invalid):
    consumer = {"app": "reader", "path": "record", "field_prefix": "reader"}
    guard = task("Validate consumer", WRITER)
    assert permits(guard, item=consumer)
    assert not permits(guard, item=consumer | invalid)


@pytest.mark.parametrize("prefix,record", [
    ("Reject a denied or", "pve_api_tokens_stored"),
    ("Reject a denied certificate", "pve_api_tokens_certificate_stored"),
])
@pytest.mark.parametrize("result,allowed", [
    ({"msg": "Invalid or missing path ['record'] with secret version 'latest'."}, True),
    ({"msg": "Forbidden: Permission Denied"}, False),
    ({"msg": "Internal Server Error"}, False),
    ({"secret": {}}, True),
])
def test_only_a_missing_path_permits_writing(prefix, record, result, allowed):
    assert permits(task(prefix), **{record: result}) is allowed


def test_cluster_ca_is_read_only_on_request():
    read = task("Read the cluster CA", WRITER)
    assert read["ansible.builtin.slurp"]["src"] == "/etc/pve/pve-root-ca.pem"
    assert read["no_log"]
    for consumer in [{}, {"certificate_field": "ca"}]:
        assert evaluate("{{ " + read["when"] + " }}", pve_api_tokens_consumers=[consumer]) is bool(consumer)


@pytest.mark.parametrize("version", [0, 7])
def test_publications_preserve_fields_with_independent_version_checks(version):
    stored = {"secret": {"keep": "value"}, "metadata": {"version": version}} if version else {}
    mint_block = task("Mint and publish")["block"]
    token = task("Publish the token", mint_block)
    ca = task("Publish the cluster CA")
    assert task("Create the token", mint_block)["no_log"]
    for entry in [task("Read the published"), task("Read the latest"), token, ca]:
        assert entry["no_log"] and entry["delegate_to"] == "localhost" and not entry["become"]
    for entry, source, fields in [
        (token, "pve_api_tokens_stored", {"id": TOKEN_ID, "value": "fixture"}),
        (ca, "pve_api_tokens_certificate_stored", {"ca": "CA"}),
    ]:
        variables = {
            source: stored,
            "pve_api_tokens_consumer": {"certificate_field": "ca", "path": "record"},
            "pve_api_tokens_id": TOKEN_ID,
            "pve_api_tokens_id_field": "id",
            "pve_api_tokens_secret_field": "value",
            "pve_api_tokens_created": {"stdout": '{"value":"fixture"}'},
            "pve_api_tokens_cluster_ca": {"content": "Q0E="},
        }
        write = entry["community.hashi_vault.vault_kv2_write"]
        assert evaluate(write["path"], **variables) == "record"
        assert evaluate(write["cas"], **variables) == version
        assert evaluate(write["data"], **variables) == stored.get("secret", {}) | fields


def test_check_mode_and_existing_tokens():
    mint_gate = task("Mint and publish")["when"]
    ca_gate = task("Publish the cluster CA")["when"]
    for conditions in [mint_gate, ca_gate]:
        assert not evaluate("{{ " + conditions[1] + " }}", ansible_check_mode=True)
    remove = task("Remove the unpublished", task("Mint and publish")["block"])
    for present in [True, False]:
        assert evaluate("{{ " + remove["when"] + " }}", pve_api_tokens_token_exists=present) is present
        assert evaluate("{{ " + mint_gate[0] + " }}", pve_api_tokens_mint=present) is present
    for value in ["CA", "old"]:
        assert evaluate(
            "{{ " + ca_gate[-1] + " }}",
            pve_api_tokens_consumer={"certificate_field": "ca"},
            pve_api_tokens_certificate_stored={"secret": {"ca": value}},
            pve_api_tokens_cluster_ca={"content": "Q0E="},
        ) is (value != "CA")

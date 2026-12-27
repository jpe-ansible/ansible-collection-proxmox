"""Render the actual allocation spec passed to the protected mount writer."""

from pathlib import Path

import jinja2
import pytest
import yaml
from ansible.plugins.filter.core import regex_replace

TASKS = Path(__file__).resolve().parents[2] / "roles/llm_model_store_seed/tasks/attach_missing_mounts.yml"
SPEC = next(
    task["vars"]["protected_pct_set_value"]
    for task in yaml.safe_load(TASKS.read_text())
    if task.get("ansible.builtin.include_role", {}).get("name") == "jacobpevans.proxmox.protected_pct_set"
)


@pytest.mark.parametrize("size, read_only", [("120G", False), ("120", False), ("120G", True)])
def test_allocation_uses_plain_gib(size, read_only):
    env = jinja2.Environment()
    env.filters["regex_replace"] = regex_replace
    item = {"models_mount_storage": "bulk", "models_mount_size": size,
            "models_mount_path": "/models", "models_mount_read_only": read_only}
    assert env.from_string(SPEC).render(item=item) == "bulk:120,mp=/models" + (",ro=1" if read_only else "")

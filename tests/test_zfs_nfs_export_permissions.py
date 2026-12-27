from pathlib import Path
from unittest import TestCase

import yaml
from ansible.plugins.test.core import match
from jinja2 import Environment


ROOT = Path(__file__).resolve().parents[1]
DATASET_TASKS = yaml.safe_load((ROOT / "roles/zfs_pools/tasks/datasets.yml").read_text())
EXPORT_TASKS = yaml.safe_load((ROOT / "roles/zfs_pools/tasks/nfs_export.yml").read_text())
PERMISSION_GUARD = [
    "zfs_dataset.value.nfs_export_permissions | default(none) is not none",
    "not (ansible_check_mode and zfs_pools_nfs_mounted.stdout | trim != 'yes')",
]


class ExportPermissions(TestCase):
    def test_export_permissions_require_a_declared_nfs_export(self):
        guard = next(
            task
            for task in DATASET_TASKS
            if task["name"].startswith("Require an NFS export when dataset export permissions")
        )

        assert guard["when"] == "item.value.nfs_export_permissions | default(none) is not none"
        assert guard["ansible.builtin.assert"]["that"] == [
            "item.value.nfs_export is defined",
            "item.value.nfs_export is not none",
            "item.value.nfs_export | string | trim | length > 0",
        ]

    def test_root_squashed_directory_permissions_follow_the_export_restriction(self):
        set_export = next(
            index
            for index, task in enumerate(EXPORT_TASKS)
            if task["name"].startswith("Set sharenfs for")
        )
        validate = next(
            index
            for index, task in enumerate(EXPORT_TASKS)
            if task["name"].startswith("Validate NFS export permissions")
        )
        set_permissions = next(
            index
            for index, task in enumerate(EXPORT_TASKS)
            if task["name"].startswith("Set the dataset root directory permissions")
        )

        assert set_export < validate < set_permissions
        assert EXPORT_TASKS[validate]["when"] == PERMISSION_GUARD
        assert all(
            task["check_mode"] is False
            for task in EXPORT_TASKS
            if task["name"].startswith(("Read the dataset mountpoint", "Read the dataset mounted state"))
        )
        assert EXPORT_TASKS[validate]["ansible.builtin.assert"]["that"] == [
            "zfs_dataset.value.nfs_export_permissions is mapping",
            "zfs_dataset.value.nfs_export_permissions.owner is defined",
            "zfs_dataset.value.nfs_export_permissions.owner is not none",
            "zfs_dataset.value.nfs_export_permissions.owner | string | trim | length > 0",
            "zfs_dataset.value.nfs_export_permissions.group is defined",
            "zfs_dataset.value.nfs_export_permissions.group is not none",
            "zfs_dataset.value.nfs_export_permissions.group | string | trim | length > 0",
            "zfs_dataset.value.nfs_export_permissions.mode is defined",
            "zfs_dataset.value.nfs_export_permissions.mode | string is match('^[0-7]{4}$')",
            "zfs_pools_nfs_mountpoint.stdout | trim is match('^/')",
            "zfs_pools_nfs_mountpoint.stdout | trim != '/'",
            "zfs_pools_nfs_mounted.stdout | trim == 'yes'",
            "zfs_pools_nfs_mountpoint_stat.stat.exists",
            "zfs_pools_nfs_mountpoint_stat.stat.isdir",
            "not zfs_pools_nfs_mountpoint_stat.stat.islnk",
        ]

        permissions = EXPORT_TASKS[set_permissions]["ansible.builtin.file"]
        assert permissions["path"] == "{{ zfs_pools_nfs_mountpoint.stdout | trim }}"
        assert permissions["state"] == "directory"
        assert permissions["owner"] == "{{ zfs_dataset.value.nfs_export_permissions.owner }}"
        assert permissions["group"] == "{{ zfs_dataset.value.nfs_export_permissions.group }}"
        assert permissions["mode"] == "{{ zfs_dataset.value.nfs_export_permissions.mode }}"
        assert EXPORT_TASKS[set_permissions]["when"] == PERMISSION_GUARD

    def test_refuse_unsafe_export_roots_and_permissions(self):
        guard = next(task for task in EXPORT_TASKS if task["name"].startswith("Validate NFS export permissions"))
        jinja = Environment()
        jinja.tests["match"] = match
        checks = [jinja.compile_expression(expr) for expr in guard["ansible.builtin.assert"]["that"]]
        permissions = {"owner": "nobody", "group": "nogroup", "mode": "0750"}
        directory = {"exists": True, "isdir": True, "islnk": False}

        def accepted(access=None, path="/data", mounted="yes", stat=None):
            return all(check(
                zfs_dataset={"value": {"nfs_export_permissions": permissions if access is None else access}},
                zfs_pools_nfs_mountpoint={"stdout": path},
                zfs_pools_nfs_mounted={"stdout": mounted},
                zfs_pools_nfs_mountpoint_stat={"stat": stat or directory},
            ) for check in checks)

        self.assertTrue(accepted())
        self.assertFalse(accepted(access=[]))
        for key in permissions:
            with self.subTest(missing=key):
                self.assertFalse(accepted(access={k: v for k, v in permissions.items() if k != key}))
            for value in ("", None, " "):
                with self.subTest(key=key, value=value):
                    self.assertFalse(accepted(access=permissions | {key: value}))
        for mode in ("755", "0888"):
            self.assertFalse(accepted(access=permissions | {"mode": mode}))
        for path in ("", "/", "relative"):
            self.assertFalse(accepted(path=path))
        self.assertFalse(accepted(mounted="no"))
        for key, value in directory.items():
            with self.subTest(stat=key):
                self.assertFalse(accepted(stat=directory | {key: not value}))

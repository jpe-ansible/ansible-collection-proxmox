# jacobpevans.proxmox

Ansible roles that configure and upgrade Proxmox VE nodes.

| Role | Does |
| --- | --- |
| `repositories` | Declares the apt sources from one list |
| `quorum_guard` | Waits for every vote and requires votes to spare |
| `snapshot` | Snapshots the root dataset and keeps the newest few |
| `nvidia_driver` | Installs one exact version of the NVIDIA open driver |
| `upgrade` | Upgrades one node: gates, snapshot, packages, restart, after checks |

## Install

Add this collection to `requirements.yml`:

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-proxmox.git
    type: git
    version: v0.1.0
```

It needs `community.general`, see [requirements.yml](requirements.yml).

## Upgrade

```yaml
- name: Upgrade the nodes one after the other
  hosts: proxmox
  serial: 1
  any_errors_fatal: true
  gather_facts: false
  roles:
    - jacobpevans.proxmox.upgrade
```

A gate that refuses changes nothing: the run fails and the next one checks again. A failure after the first change
writes `upgrade_hold_file` to the cluster file system, and every later run refuses until a person removes that file.
Each gate and check is one `upgrade_problem_*` variable in `roles/upgrade/vars/main.yml`.
To run only the gates or only the after checks, include the role with `tasks_from: gates` or `tasks_from: verify`.

## Test

```shell
ansible-galaxy collection install -r requirements.yml
ANSIBLE_ROLES_PATH=roles ansible-playbook -i localhost, tests/site.yml
```

## Licence

Apache-2.0

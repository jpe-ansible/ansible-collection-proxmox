# jacobpevans.proxmox

Ansible roles that configure and upgrade Proxmox VE nodes.

| Role | Does |
| --- | --- |
| [repositories](roles/repositories/README.md) | Declares the apt sources from one list |
| [quorum_guard](roles/quorum_guard/README.md) | Checks configured vote headroom or waits for full membership and spare votes |
| [snapshot](roles/snapshot/README.md) | Snapshots the root dataset and keeps the newest few |
| [nvidia_driver](roles/nvidia_driver/README.md) | Installs one exact version of the NVIDIA open driver |
| [hardware_facts](roles/hardware_facts/README.md) | Reports the board, CPU, memory, PCI, drives and power supplies of a node |
| [pve_disk_inventory](roles/pve_disk_inventory/README.md) | Reads physical drives and optionally publishes a combined inventory |
| [pve_host_network](roles/pve_host_network/README.md) | Checks management routing, stages a pinned bridge uplink and manages routed interfaces |
| [pve_network_maintenance](roles/pve_network_maintenance/README.md) | Coordinates fencing and backup pauses during network maintenance |
| [pve_cluster](roles/pve_cluster/README.md) | Creates or joins declared cluster members and verifies primary quorum and votes |
| [pve_full_system_stress](roles/pve_full_system_stress/README.md) | Run bounded stress stages with hardware and workload guards |
| [fan_control](roles/fan_control/README.md) | Configure CoolerControl profiles and boot activation |
| [node_watchdog](roles/node_watchdog/README.md) | Configure watchdog providers and verify armed liveness checks |
| [idrac_power](roles/idrac_power/README.md) | Query chassis state and request guarded IPMI power changes |
| [node_scheduled_wake](roles/node_scheduled_wake/README.md) | Schedule IPMI wake timers for explicit targets |
| [node_auto_poweroff](roles/node_auto_poweroff/README.md) | Schedule graceful shutdown with a local systemd timer |
| [protected_pct_set](roles/protected_pct_set/README.md) | Runs one `pct set` and keeps the protection of the container |
| [container_start](roles/container_start/README.md) | Start approved LXC services on their live nodes |
| [guest_power](roles/guest_power/README.md) | Control power for one guest or a selected node |
| [pve_bulk_data_compare](roles/pve_bulk_data_compare/README.md) | Compare frozen ZFS datasets and restore readonly properties |
| [pve_guest_evacuation](roles/pve_guest_evacuation/README.md) | Archive a stopped guest and verify the backup |
| [pve_guest_evacuation_restore](roles/pve_guest_evacuation_restore/README.md) | Restore one verified guest archive to explicit storage |
| [pve_guest_evacuation_lxc_managed_volumes](roles/pve_guest_evacuation_lxc_managed_volumes/README.md) | Transfer and verify stopped LXC managed volumes |
| [upgrade](roles/upgrade/README.md) | Upgrades one node: gates, snapshot, packages, restart, after checks |
| [zfs_pools](roles/zfs_pools/README.md) | Reconciles ZFS datasets, exports and storage registrations |
| [pve_notifications](roles/pve_notifications/README.md) | Manages one ntfy webhook and adds missing matchers |
| [pve_config_backup](roles/pve_config_backup/README.md) | Archives the cluster configuration and retains recent copies |
| [hba_storcli](roles/hba_storcli/README.md) | Checks controller drive states for passthrough |

## Install

Add this collection to `requirements.yml`:

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-proxmox.git
    type: git
    version: v0.1.0
```

It needs `community.general`, `community.hashi_vault` and `community.proxmox`, see [requirements.yml](requirements.yml).

Or build and install from a local checkout:

```shell
ansible-galaxy collection build
ansible-galaxy collection install ./jacobpevans-proxmox-*.tar.gz
```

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
python3 -m unittest discover -s tests -p 'test_zfs*.py'
```

## Tested with

- `ansible-core` 2.21 and 2.22

## Support and contributing

- Report issues on [GitHub Issues](https://github.com/jpe-ansible/ansible-collection-proxmox/issues).
- This collection follows the [Ansible Code of Conduct](https://docs.ansible.com/ansible/latest/community/code_of_conduct.html).
- Releases follow [Semantic Versioning](https://semver.org/); see [CHANGELOG.md](CHANGELOG.md).
- See the [Ansible collections contributor guide](https://docs.ansible.com/projects/ansible/latest/community/collection_contributors/index.html).

## Licence

Apache-2.0

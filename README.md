# jacobpevans.proxmox

Ansible roles that configure and upgrade Proxmox VE nodes.

## Supported systems

| Role | Purpose | Systems |
| --- | --- | --- |
| [repositories](roles/repositories/README.md) | Declares the apt sources from one list | Debian 13 |
| [quorum_guard](roles/quorum_guard/README.md) | Checks configured vote headroom or waits for full membership and spare votes | Debian 13 |
| [snapshot](roles/snapshot/README.md) | Snapshots the root dataset and keeps the newest few | Debian 13 |
| [nvidia_driver](roles/nvidia_driver/README.md) | Installs one exact version of the NVIDIA open driver | Debian 13 |
| [hardware_facts](roles/hardware_facts/README.md) | Reports the board, CPU, memory, PCI, drives and power supplies of a node | Debian 13 |
| [pve_disk_inventory](roles/pve_disk_inventory/README.md) | Reads physical drives and optionally publishes a combined inventory | Debian 12, Debian 13 |
| [pve_host_network](roles/pve_host_network/README.md) | Check management routing and stage network changes | Debian 12, Debian 13 |
| [pve_network_maintenance](roles/pve_network_maintenance/README.md) | Coordinates fencing and backup pauses during network maintenance | Debian 12, Debian 13 |
| [pve_cluster](roles/pve_cluster/README.md) | Create or join a cluster and verify quorum and votes | Debian 12, Debian 13 |
| [pve_full_system_stress](roles/pve_full_system_stress/README.md) | Run bounded stress stages with hardware and workload guards | Debian 12, Debian 13 |
| [fan_control](roles/fan_control/README.md) | Configure CoolerControl profiles and boot activation | Debian 13 |
| [node_watchdog](roles/node_watchdog/README.md) | Configure watchdog providers and verify armed liveness checks | Debian 12, Debian 13 |
| [idrac_power](roles/idrac_power/README.md) | Query chassis state and request guarded IPMI power changes | Debian 12, Debian 13 |
| [node_scheduled_wake](roles/node_scheduled_wake/README.md) | Schedule IPMI wake timers for explicit targets | Debian 12, Debian 13 |
| [node_auto_poweroff](roles/node_auto_poweroff/README.md) | Schedule graceful shutdown with a local systemd timer | Debian 12, Debian 13 |
| [protected_pct_set](roles/protected_pct_set/README.md) | Runs one `pct set` and keeps the protection of the container | Debian 13 |
| [container_start](roles/container_start/README.md) | Start approved LXC services on their live nodes | Debian 12, Debian 13 |
| [guest_power](roles/guest_power/README.md) | Control power for one guest or a selected node | Debian 12, Debian 13 |
| [pve_bulk_data_compare](roles/pve_bulk_data_compare/README.md) | Compare frozen ZFS datasets and restore readonly properties | Debian 12, Debian 13 |
| [pve_guest_evacuation](roles/pve_guest_evacuation/README.md) | Archive a stopped guest and verify the backup | Debian 12, Debian 13 |
| [pve_guest_evacuation_restore](roles/pve_guest_evacuation_restore/README.md) | Restore one verified guest archive to explicit storage | Debian 12, Debian 13 |
| [pve_guest_evacuation_lxc_managed_volumes](roles/pve_guest_evacuation_lxc_managed_volumes/README.md) | Transfer stopped LXC volumes | Debian 12, Debian 13 |
| [upgrade](roles/upgrade/README.md) | Upgrades one node: gates, snapshot, packages, restart, after checks | Debian 13 |
| [zfs_pools](roles/zfs_pools/README.md) | Reconciles ZFS datasets, exports and storage registrations | Debian 12, Debian 13 |
| [pve_notifications](roles/pve_notifications/README.md) | Manages one ntfy webhook and adds missing matchers | Debian 12, Debian 13 |
| [pve_config_backup](roles/pve_config_backup/README.md) | Archives the cluster configuration and retains recent copies | Debian 12, Debian 13 |
| [hba_storcli](roles/hba_storcli/README.md) | Checks controller drive states for passthrough | Debian 12, Debian 13 |
| [bmc_console_user](roles/bmc_console_user/README.md) | Manage restricted console accounts | Debian 13 |
| [cluster_ssh_trust](roles/cluster_ssh_trust/README.md) | Manage root SSH trust between cluster peers | Debian 12, Debian 13 |
| [docker_lxc_features](roles/docker_lxc_features/README.md) | Configure Docker container features | Debian 12, Debian 13 |
| [idrac_kiosk](roles/idrac_kiosk/README.md) | Display console viewers in a Wayland kiosk | Debian 13 |
| [llm_model_store_seed](roles/llm_model_store_seed/README.md) | Attach model stores and seed pinned model files | Debian 12, Debian 13 |
| [lxc_features](roles/lxc_features/README.md) | Configure nesting features on selected containers | Debian 12, Debian 13 |
| [lxc_gpu_features](roles/lxc_gpu_features/README.md) | Restrict container GPU access to the published selection | Debian 12, Debian 13 |
| [lxc_storage_mount_sizes](roles/lxc_storage_mount_sizes/README.md) | Attach or grow declared storage mounts after capacity checks | Debian 12, Debian 13 |
| [media_lxc_features](roles/media_lxc_features/README.md) | Configure media container mounts and device access | Debian 12, Debian 13 |
| [oci_app_upgrade](roles/oci_app_upgrade/README.md) | Replace container images while keeping data volumes | Debian 13 |
| [pve_api_tokens](roles/pve_api_tokens/README.md) | Manage scoped API tokens | Debian 13 |
| [pve_backup_jobs](roles/pve_backup_jobs/README.md) | Manage scheduled backups and container backup flags | Debian 12, Debian 13 |
| [pve_ha](roles/pve_ha/README.md) | Manage HA membership, placement and storage replication | Debian 13 |
| [pve_lxc_datastore_mount](roles/pve_lxc_datastore_mount/README.md) | Manage datastore mounts and container CPU weight | Debian 12, Debian 13 |
| [pve_proxman_operator](roles/pve_proxman_operator/README.md) | Provision the ProxMan operator | Debian 13 |
| [pve_repositories](roles/pve_repositories/README.md) | Manage package sources and container templates | Debian 13 |
| [pve_snapshot](roles/pve_snapshot/README.md) | Create a timestamped ZFS root snapshot | Debian 13 |
| [pve_upgrade](roles/pve_upgrade/README.md) | Upgrade one node with an HA drain | Debian 13 |

Systems are those that the role metadata declares or a Molecule scenario runs.

The `nvidia_driver` role downloads from an x86_64 repository.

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

## License

Apache-2.0

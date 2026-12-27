# pve_network_maintenance

Opens and closes a maintenance window with `pvesh` and `ha-manager`.
Run the phases separately on the same config host. While high availability
(HA) is disarmed, fencing, automatic restarts and relocation are unavailable.
Keep the window short. Close an existing window with the same implementation
and pause record that opened it.

## Usage

```yaml
- name: Coordinate a network maintenance window
  hosts: proxmox
  become: true
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.pve_network_maintenance
      vars:
        pve_network_maintenance_config_host: "{{ maintenance_node }}"
        pve_network_maintenance_phase: "{{ requested_phase }}"
```

Set `requested_phase` to `pre` before maintenance and `post` immediately
afterward. Preview each invocation with `--check` to perform reads without
changing the window or waiting for transitions.

Only `pve_network_maintenance_config_host` runs the commands. It defaults to
`pve_cluster_primary_host` or `proxmox_node_names.primary`. A missing selector
or a play that excludes the selected member fails.

## Open

The cluster must report quorum and online members. HA resources in
`pve_network_maintenance_blocked_ha_states` (error, fence or recover) block the run.
The role records enabled backup jobs before pausing them. Set
`pve_network_maintenance_backup_job_id_filter` to restrict the selection.
Reopening preserves prior pauses.

The role drains `pve_network_maintenance_drain_task_types` (vzdump and
vzreplication) and active replication processes on each member. A drain failure
re-enables only the current run's jobs and restores the previous record.
The role then issues a freeze disarm if needed and requires disarmed fencing
and all local resource managers (LRMs) idle or released. A failure at this
stage leaves the pause record available for recovery.

## Close

After quorum and all members return, the role arms HA and waits for confirmed
armed fencing before resuming backups. It enables only recorded jobs that
still exist and remain disabled, then removes the record. Finally, it requires
zero replication failures on every member. Repeating a completed phase avoids
duplicate fencing and backup changes.

## State and waits

`pve_network_maintenance_state_dir` defaults to `/var/lib/pve-network-maintenance`
(mode `0700`). `pve_network_maintenance_state_file` defaults to `state.json`
there (mode `0600`). Both `pve_network_maintenance_state_owner` and
`pve_network_maintenance_state_group` default to `root`.

Each wait uses the prefix `pve_network_maintenance_` and the suffixes
`_timeout` and `_delay` in seconds.

| Wait | Timeout | Delay |
| --- | ---: | ---: |
| `drain` | 1800 | 15 |
| `disarm` (both transitions) | 600 | 10 |
| `quorum` | 1200 | 15 |
| `replication` | 600 | 15 |

The fencing and LRM patterns match Proxmox VE 9.2 status output.
See [meta/argument_specs.yml](meta/argument_specs.yml) for all matchers,
computed conditions and classification inputs.

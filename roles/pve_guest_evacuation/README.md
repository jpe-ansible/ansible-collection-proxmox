# pve_guest_evacuation

Archive one guest to shared NFS staging. The role is disabled by default. It accepts only the archive phase.
The request must identify the source, target and staging host, one positive VMID, a unique run ID, the storage ID,
server, export and writable evidence directory.

The role verifies placement, locks, HA ownership, replication, snapshots, pending frees, external devices and
mounts. It checks both nodes' storage views and available space before stopping the guest. A graceful shutdown
that leaves the guest running is followed by a forced stop. A guest still running after that blocks the backup.

The role runs `vzdump` in stop mode with Zstandard. The local workspace defaults to `/var/tmp` so unprivileged
containers can use staging with root squashing. The thread count defaults to zero for automatic selection.

Each checkpoint replaces the same mode `0600` file named `<run_id>-<vmid>.json`. Use a fresh run ID.
The final `archive_verified` record includes the source configuration, original archive list, new volume ID,
size, SHA-256 and extracted configuration. Keep the guest stopped and retain this record for restore.
This role never removes the source or restores the archive.

## Usage

```yaml
- name: Archive the selected guest
  hosts: "{{ pve_guest_evacuation_source_node }}"
  become: true
  serial: 1
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.pve_guest_evacuation
      vars:
        pve_guest_evacuation_enabled: true
```

Supply the required inputs through inventory or request variables. Validate the host selection before the play
so an empty inventory match fails. Set `proxmox_node_name` on a node when its API name differs from its inventory key.
See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

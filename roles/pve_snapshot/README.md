# pve_snapshot

Create a ZFS restore point for the host operating system. Guest disks on separate datasets need their own backups.
The role keeps every existing snapshot. Use `snapshot` separately for managed retention.

## Usage

```yaml
- name: Snapshot the boot environment
  hosts: proxmox
  become: true
  roles:
    - role: jacobpevans.proxmox.pve_snapshot
      vars:
        pve_snapshot_dataset: tank/root
```

The default dataset is the standard Proxmox ZFS root. Confirm it before running.
Set `pve_snapshot_enabled` to false to skip the role. Check mode verifies the dataset.
The role appends a UTC timestamp to `pve_snapshot_prefix` and reports `pve_snapshot_name` for recovery.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

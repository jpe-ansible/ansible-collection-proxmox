# pve_guest_evacuation_restore

Restore one verified archive to an unused guest ID. This role is disabled by default.
Run it on the target and name the source, target and staging inventory keys explicitly.

## Before restoring

Supply the original archive run ID, a new restore run ID, the staging evidence directory, the VMID, guest type,
source configuration digest, archive SHA-256 and destination storage. Use the values from the completed
`archive_verified` record written by `pve_guest_evacuation`. The staging directory must belong to root with mode
`0700`. The role checks the recorded staging export, archive checksum, compressed stream and extracted configuration.

The destination must be active, distinct from backup storage and support `images` for QEMU or `rootdir` for LXC.
Target snapshots or an existing QEMU or LXC guest with the same VMID block the restore.

## Result and recovery

The role runs `qmrestore` or `pct restore` and verifies the stopped guest, its configuration and every backed volume
on the requested storage. It publishes a new root-owned `0600` record with the `restore_verified` checkpoint.
Existing temporary or final evidence blocks publication. A failure before publication records `restore_failed`
when possible. The role preserves partial targets for investigation and never starts, removes or rolls back a guest.

Managed LXC mountpoints are refused by default because the target volumes may be empty.
Set `pve_guest_evacuation_restore_lxc_mountpoint_strategy` to `manifested_copy` to leave a stopped target with
`restore_pending_managed_mount_copy` evidence. Complete that transfer with `pve_guest_evacuation_lxc_managed_volumes`.

## Usage

```yaml
- name: Restore one archive without starting the guest
  hosts: "{{ pve_guest_evacuation_restore_target_node }}"
  become: true
  serial: 1
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.pve_guest_evacuation_restore
      vars:
        pve_guest_evacuation_restore_enabled: true
```

Supply the required inputs through inventory or request variables. Validate the host selection before the play
so an empty inventory match fails. Set `proxmox_node_name` on a node when its API name differs from its inventory key.
See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

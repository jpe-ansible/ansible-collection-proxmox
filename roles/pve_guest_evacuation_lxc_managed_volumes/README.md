# pve_guest_evacuation_lxc_managed_volumes

Transfer managed LXC `mpN` volumes after a restore leaves empty mountpoints.
The role is disabled by default. Run it on the source after `pve_guest_evacuation_restore`
publishes a `restore_pending_managed_mount_copy` record.

## Before transfer

Supply the inventory keys of the source, target and staging host, the staging evidence directory, the archive
and restore run IDs, a new transfer run ID, VMID, source configuration digest, archive SHA-256 and destination storage.
Both guests must be stopped. The role checks the mount options and binds each real directory to one ZFS dataset.
Snapshots or existing target data block a new copy.

Supply the source SSH identity and known-hosts file under `/root`, owned by root with mode `0400` or `0600`.
Pin exactly one ED25519 host key. The rsync endpoint must match the target's `ansible_host` or the approved
canonical name. Both names must resolve to a common IPv4 address on the source when using the canonical name.

The copy preserves numeric IDs, hard links, ACLs, extended attributes and sparse files. A checksum dry run
must report no changes, including extra target files. The role compares byte and file counts, metadata, content,
hard links, ACLs and extended attributes before publishing a new root-only `transfer_verified` record.
Existing records and temporary paths block publication.

## Resume verification

A failure preserves the stopped target. Only a completed copy with clean checksum results that failed building
the source manifest can resume. Supply a new run ID, `pve_guest_evacuation_lxc_managed_volumes_resume_from_run_id`
and the failed record's SHA-256 in `pve_guest_evacuation_lxc_managed_volumes_resume_evidence_sha256`.
The immutable record must match the request, stopped guests and current volume mappings.
The role skips the copy and verifies the preserved data again. An interrupted copy cannot be merged into or overwritten.

## Usage

```yaml
- name: Transfer managed LXC mountpoints
  hosts: "{{ pve_guest_evacuation_lxc_managed_volumes_source_node }}"
  become: true
  serial: 1
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.pve_guest_evacuation_lxc_managed_volumes
      vars:
        pve_guest_evacuation_lxc_managed_volumes_enabled: true
```

Supply the required inputs through inventory or request variables. Validate the host selection before the play
so an empty inventory match fails. Set `proxmox_node_name` on a node when its API name differs from its inventory key.
See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

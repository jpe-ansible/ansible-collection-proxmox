# snapshot

Snapshots the root dataset of the node and keeps the newest `snapshot_keep` snapshots with the prefix of this role.

## Usage

```yaml
- name: Use snapshot
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.snapshot
      vars:
        snapshot_keep: 3
```

Other snapshots are never removed. The role fails when an old snapshot has a clone.

Every variable is described in [defaults/main.yml](defaults/main.yml).

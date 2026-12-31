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

These tasks never remove other snapshots. The role fails when an old snapshot has a clone.

## Expired snapshots

`prune.yml` finds snapshots on every dataset of the node by name prefix and age. It only lists them until
`snapshot_prune_delete` is true.

```yaml
- name: Remove restore points after two weeks
  hosts: proxmox
  tasks:
    - name: Prune
      ansible.builtin.include_role:
        name: jacobpevans.proxmox.snapshot
        tasks_from: prune
      vars:
        snapshot_prune_prefixes: [before-, rebuild-]
        snapshot_prune_max_age_days: 14
        snapshot_prune_delete: true
```

It never selects a snapshot with a hold or a clone, a guest snapshot of Proxmox VE, or one that this role, sanoid,
syncoid, vzdump or storage replication made. To keep a snapshot past its age, for example as the base of an incremental copy, put a
`zfs hold` on it. A copy needs the hold on both ends.

Every variable is described in [defaults/main.yml](defaults/main.yml).

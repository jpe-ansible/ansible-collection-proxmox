# quorum_guard

Waits for every expected vote of the cluster and fails when the cluster cannot lose `quorum_guard_min_headroom` votes.

## Usage

```yaml
- name: Use quorum_guard
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.quorum_guard
      vars:
        quorum_guard_min_headroom: 1
```

Every variable is described in [defaults/main.yml](defaults/main.yml).

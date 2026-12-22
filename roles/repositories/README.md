# repositories

Declares the apt sources of a Proxmox VE node from one list and removes the files in `repositories_absent`.

## Usage

```yaml
- name: Use repositories
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.repositories
      vars:
        repositories_absent:
          - /etc/apt/sources.list.d/old.sources
```

The default sources are the public Proxmox VE and Ceph repositories without a subscription.

Every variable is described in [defaults/main.yml](defaults/main.yml).

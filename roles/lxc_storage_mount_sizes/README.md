# lxc_storage_mount_sizes

Attach or grow declared storage mounts after checking live capacity.

## Usage

```yaml
- name: Attach or grow declared storage mounts after checking live capacity
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.lxc_storage_mount_sizes
      vars:
        containers_from_tofu:
          example:
            ansible_pct_vmid: 101
            storage_mount_points:
              - {mp_index: 0, path: /srv/data, size: 2G, volume: store}
```

The role checks live placement, status, locks and the configuration digest.
It refuses shrinkage, conflicting paths or storage, and unreadable capacity.
Free bytes must exceed the allocation or growth plus the margin (10 GiB by default).
A pending attachment reboots a running guest or starts a stopped guest.

Check mode reports proposed attachments and refuses actual growth.
Inspect `lxc_storage_mount_sizes_outcomes` for each decision. A failed resize
also fails the play. An explicit selector must match declared storage.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

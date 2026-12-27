# pve_lxc_datastore_mount

Reconcile a datastore bind mount and container CPU weight.

## Usage

```yaml
- name: Reconcile a datastore bind mount and container CPU weight
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_lxc_datastore_mount
      vars:
        pve_lxc_datastore_mount_containers:
          "101":
            source: /srv/datastore
            mountpoint: /mnt/data
            backup: false
            cpuunits: 50
```

A declaration owns `mp0` and replaces a different mount there. Verify the index before enabling it.
By default the source must be an exact mount on a separate filesystem.
Set `require_source_mountpoint: false` only for a deliberate directory bind.

Absent guests are skipped. The role preserves protection during each update.
Only a running guest whose mount changed reboots.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

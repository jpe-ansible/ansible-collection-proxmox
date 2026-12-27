# pve_config_backup

Archives the cluster configuration on one selected member. The timer runs daily at 06:00 UTC
with up to 20 minutes of fixed randomized delay and catches up on missed runs.
Disabling the role stops and disables the timer. It leaves the archives in place.

## Usage

```yaml
- name: Back up the cluster configuration
  hosts: archive_writer
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_config_backup
      vars:
        pve_config_backup_enabled: true
        pve_config_backup_archive_dir: /srv/archives/config
```

Select one member with access to the destination. The source defaults to `/etc/pve`.
Use an absolute archive path outside the source tree. Keep the archives private because they can contain keys.
The script keeps the newest 14 matching archives by default. A failed tar leaves the prior archives in place.
Supply the optional healthcheck URL through a secret variable. The installed script is readable only by root.

## Restore check

Extract a selected archive with `tar xzf` in an empty scratch directory and compare it with the expected configuration.
Restoring into the cluster filesystem is a separate operator action.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

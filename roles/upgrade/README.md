# upgrade

Upgrades one Proxmox VE node: gates, root snapshot, packages, restart and after checks.

## Usage

```yaml
- name: Use upgrade
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.upgrade
      vars:
        upgrade_release: "9.3"
        upgrade_backup_storage: backups
        upgrade_dns_servers: [192.0.2.1]
        upgrade_dns_name: example.com
```

Run it with `serial: 1` and `any_errors_fatal: true`. A gate that refuses changes nothing. A failure after the first
change writes `upgrade_hold_file`, and later runs refuse until a person removes it.

Right before the restart the role shuts down the HA guests that run on the node, each with `upgrade_ha_stop_timeout`
seconds, and lets HA start them again afterwards, also when the restart fails.

Include the role with `tasks_from: gates` or `tasks_from: verify` to run only the gates or only the after checks.

A new kernel gets one start, and the kernel that ran before stays the default until the after checks have passed. If the new
one hangs, a power cycle starts the old one. This needs boot partitions that `proxmox-boot-tool` manages. The role keeps the
kernel that ran before on them and takes every other kernel off the tool's manual list.

After the restart the role waits until the node has started its own guests, then starts each guest that ran before and is
still off, except HA guests. It names each guest that was off before and now runs because of `onboot`, and stops none.

Every variable is described in [defaults/main.yml](defaults/main.yml).

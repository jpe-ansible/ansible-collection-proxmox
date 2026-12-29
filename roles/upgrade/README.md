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

Set `upgrade_restart: false` to install packages and report a needed restart without restarting the node. A later normal
run finds those packages installed since boot and restarts the node. With `false` the gates refuse
while the after checks of an earlier upgrade are still due. Such a run

- pins the running kernel before it installs a new one, so a node that restarts by itself starts the kernel it knows.
  The next normal run removes the pin;
- leaves the NVIDIA driver alone while another version than the declared one is loaded, and names both versions. It
  refuses when the package that holds the loaded version is missing;
- still restarts services: `corosync` and the cluster and HA packages of Proxmox VE restart their own while they are
  installed. So run it on one node at a time too, with every vote present.

Include the role with `tasks_from: gates` or `tasks_from: verify` to run only the gates or only the after checks.

Until the after checks have passed, a new kernel gets only one start. If it crashes during that start, the node restarts by
itself after ten seconds with the kernel that ran before, and the after checks stop the run. If it hangs without a crash, a
power cycle does the same. The role keeps the earlier kernel on the boot partitions and takes every other one off the manual
list of `proxmox-boot-tool`.

- A node whose boot partitions `proxmox-boot-tool` does not manage gets no such way back.
- A node that starts by legacy BIOS while its boot partition also holds UEFI entries gets none either.

After the restart the role waits until the node has started its own guests, then starts each guest that ran before and is
still off, except HA guests. It names each guest that was off before and now runs because of `onboot`, and stops none.

Every variable is described in [defaults/main.yml](defaults/main.yml).

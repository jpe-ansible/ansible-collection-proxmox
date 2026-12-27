# node_watchdog

Select a watchdog kernel module and manage a device-free liveness daemon where compatible.

## Usage

```yaml
- name: Configure watchdog providers and verify armed liveness checks
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.node_watchdog
      vars:
        node_watchdog_enabled: false
        node_watchdog_arm: false
```

Set `node_watchdog_enabled` to true to configure the node. Supply a hardware class and module map or name the module directly.
An unknown class selects `softdog`, which depends on a running kernel.

The role records the module for the next boot. It never restarts `watchdog-mux`.
When the HA manager is installed the role leaves the conflicting daemon package alone.
Otherwise the daemon starts by default on opted-in nodes and can reboot the node after sustained check failures.
Set `node_watchdog_arm` to false while enabled to stop and disable the daemon.

The optional liveness test checks the cluster filesystem and accepts both online and degraded pools.
Review the file, load, memory and timeout limits before arming.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

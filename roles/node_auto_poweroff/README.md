# node_auto_poweroff

Manage a nonpersistent shutdown timer on each selected node.

## Usage

```yaml
- name: Schedule graceful shutdown with a local systemd timer
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.node_auto_poweroff
      vars:
        node_auto_poweroff_enabled: false
```

The timer is disabled by default. Opt in per node with `node_auto_poweroff_enabled`.
The daily trigger defaults to 22:00 local time with a fixed random delay of up to 1800 seconds.
A missed trigger never causes a catch-up shutdown. The oneshot requests a graceful, nonblocking poweroff.

Setting the flag to false stops and disables a previously installed timer. Docker only renders the units.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

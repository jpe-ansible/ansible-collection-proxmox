# pve_host_network

Checks the default route against the untagged management bridge. By default
`pve_host_network_fail_on_drift` fails detection if the route uses another interface.
Set it to `false` to report drift and continue.

## Usage

```yaml
- name: Preview the network configuration
  hosts: proxmox
  gather_facts: true
  become: true
  serial: 1
  check_mode: true
  roles:
    - role: jacobpevans.proxmox.pve_host_network
      vars:
        pve_host_network_enforce: true
        pve_host_network_uplink_mac: "{{ permanent_mac }}"
```

## Staging the management bridge

`pve_host_network_enforce` defaults to `false`. When enabled, the role requires
a permanent Ethernet MAC and a `nicN` name in `pve_host_network_uplink` (default `nic0`).
The same name goes into the systemd link and the bridge port on
`pve_host_network_bridge` (default `vmbr0`). `pve_host_network_vlan_aware`
defaults to `true` and `pve_host_network_vids` to `2-4094`.

Supply `pve_host_network_address` with a prefix and `pve_host_network_gateway`
or let the role read the default interface's IPv4 address and gathered gateway.
Missing values stop enforcement before any file changes.

Check the MAC, bridge, firewall and software-defined network references one node at a time.
Keep console access available. The role backs up `/etc/network/interfaces`, rebuilds
initramfs when the link changes and leaves the management network running.
Reboot during a maintenance window and verify the route and cluster connectivity
before proceeding. Restore the previous files from the console if needed.

## Extra routed interfaces

Outside check mode the role always manages `/etc/network/interfaces.d/ansible-extra-interfaces`,
even with enforcement off. The default empty list removes that file. A changed
nonempty file triggers `ifup` for each declared interface.

Declare `pve_host_network_extra_interfaces` once per node as a list of
`name`, `address` (with prefix) and optional `comment` mappings. Inventory can
reference `pve_host_network_private_extra_interfaces` or pair
`pve_host_network_corosync_link1_interface` with `pve_host_network_corosync_link1_address`.
An entry with both fields empty is ignored. A partial entry or a name that
matches the bridge or uplink fails validation.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

# pve_upgrade

Upgrade and reboot PVE nodes with an HA maintenance drain. Set
`pve_node_cpu_vendor` in inventory as a map of PVE node names to `amd` or
`intel`. Available `ansible_processor` facts are a fallback. A running HA VM
without complete vendor and strict affinity data stops the upgrade before
maintenance.

A node with the NVIDIA driver is refused before any change. The role
`upgrade` upgrades those nodes.

Never live-migrate a VM across CPU vendors. If a VM's strict affinity includes
a different vendor, the drain relocates it cold to an available same-vendor
node. If none is available, the role stops it and lets HA restart it cold
after the source enters maintenance. Same-vendor VMs use the normal live
drain. LXC guests move by restart.

## Usage

Use a serial play, power on voters and create a restore point first. The caller owns target selection
and package sources. Require full membership and a spare vote before changes.

```yaml
- name: Upgrade one node at a time
  hosts: proxmox
  serial: 1
  max_fail_percentage: 0
  become: true
  roles:
    - role: jacobpevans.proxmox.quorum_guard
    - role: jacobpevans.proxmox.pve_upgrade
```

Use `refuse_gpu` before any preparatory changes and `wait_full_quorum` to check rejoining voters.
The role stops on a failed backup query or exhausted wait budget. Set `pve_upgrade_reboot` to false
to defer reboot. After a reboot it requires full votes and HA resources free of fencing and errors.
A change in the reported major version fails verification.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

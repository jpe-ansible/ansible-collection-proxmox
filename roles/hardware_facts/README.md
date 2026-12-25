# hardware_facts

Reports what a node physically contains: board, CPU, memory modules, PCI devices, display adapters, drives, power supplies and the pools the drives belong to.

## Usage

```yaml
- name: Use hardware_facts
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.hardware_facts
      vars:
        hardware_facts_categories: [memory, psu]
```

Every command is a read, and nothing is installed, changed or restarted. `report` writes nothing; `artifact` also writes one controller-side file for the hosts
of the play, and a play that targeted fewer hosts than `hardware_facts_group` holds refuses to write it.

The drives of a host in `hardware_facts_proxmox_group` are read through the `pve_disk_inventory` role, which this collection does not carry; every other host
reports its `ansible_devices` fact instead.

Every variable is described in [defaults/main.yml](defaults/main.yml).

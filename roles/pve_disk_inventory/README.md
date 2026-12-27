# pve_disk_inventory

Collects physical drive records through the local Proxmox VE API.

The role reads each node's disk list, excludes the configured media types
and adds the node identity to each remaining record. It preserves the
other fields returned by the API.

## Usage

```yaml
- name: Read physical drives without publishing an artifact
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_disk_inventory
      vars:
        pve_disk_inventory_publish: false
```

The resulting fact is `pve_disk_inventory_node_drives`.

## Publication

`pve_disk_inventory_publish` enables a combined JSON artifact on the
controller. The top-level `drives` key contains the drive records.

A node reporting no usable drives fails the collection. A play targeting
fewer members than `pve_disk_inventory_group` cannot replace the combined
artifact unless `pve_disk_inventory_allow_partial` is explicitly enabled.

Consumers that remove missing devices must verify complete node coverage
before accepting a replacement artifact.

The role requires gathered hardware facts and access to the local `pvesh`
command. It does not install software or change node configuration.

Every input is described in [meta/argument_specs.yml](meta/argument_specs.yml).

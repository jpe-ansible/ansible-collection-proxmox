# container_start

Start only the requested LXC services. Supply `tofu_data.containers` as a mapping from service name to
`hostname`, `node` and numeric `vmid`. An empty allowlist performs no node reads or writes.

## Usage

```yaml
- name: Start approved containers
  hosts: localhost
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.container_start
      vars:
        tofu_data: "{{ published_inventory }}"
        container_start_services: "{{ approved_services }}"
```

The first usable cluster response determines current placement. The role checks the VMID, type and name
before running `pct start` on the live node. It verifies running status even for an already running guest.
Use inventory access with permission to read placement and start those containers. Active requests refuse check mode.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

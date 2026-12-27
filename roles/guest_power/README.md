# guest_power

Apply one explicit power request. The role reads live placement with `pvesh` and calls `qm` or `pct` on the
matching node. Check mode refuses all actions. Allow inventory access to the selected nodes and their guest commands.

## Usage

```yaml
- name: Apply a single guest request
  hosts: localhost
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.guest_power
      vars:
        guest_power_vmid: "{{ requested_vmid }}"
        guest_power_type: qemu
        guest_power_action: start
```

Use `start`, `stop`, `shutdown`, `reboot` or `reset`. Reboot and reset require a running guest. Only QEMU
supports reset. Start and stop leave a guest already in the requested state alone. The role polls for the final state
and adds the live node to the `guest_power_node` inventory group for caller readback.

## Node-wide actions

For `startall` or `stopall`, supply `guest_power_node` from the `proxmox` inventory group and omit guest type
and VMID. An optional comma-separated `guest_power_vms` selects guests on that node. Start requires quorum.
The node submits a task and returns its UPID. Follow it with this play to verify all selected guests.
Without a filter, start checks onboot guests and stop checks every guest.

```yaml
- name: Verify a node-wide action
  hosts: guest_power_node
  gather_facts: false
  tasks:
    - name: Wait for the requested state
      ansible.builtin.include_role:
        name: jacobpevans.proxmox.guest_power
        tasks_from: verify_node_guests
      vars:
        guest_power_verify_guests: "{{ hostvars['localhost'].guest_power_verify_guests }}"
        guest_power_wanted_status: "{{ hostvars['localhost'].guest_power_wanted_status }}"
```

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

# idrac_power

Delegate IPMI operations to a separate controller and wait for the requested power state.

## Usage

```yaml
- name: Query chassis state and request guarded IPMI power changes
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.idrac_power
      vars:
        idrac_power_action: status
        idrac_power_controller: "{{ power_controller }}"
        idrac_power_bmc_host: "{{ controller_endpoint }}"
        idrac_power_username: "{{ controller_user }}"
        idrac_power_password: "{{ controller_password }}"
```

The default `status` action reports the state, faults and recent events. With no BMC endpoint it does nothing.
Set `idrac_power_restore_policy` explicitly to manage AC recovery, including during status runs.
The controller defaults to the first entry in `idrac_power_node_names` other than the inventory and node names of the target.

Use `"on"` to wait for SSH or `"off"` for a graceful ACPI shutdown. The role never forces power off.
The caller decides whether to include the role for automatic cycling using `idrac_power_autocycle` and its own target selection.
Check mode reads the current state without issuing power or policy changes. Docker skips the role.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

# node_scheduled_wake

Install one nonpersistent timer and one IPMI power-on service per requested target.

## Usage

```yaml
- name: Schedule IPMI wake timers for explicit targets
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.node_scheduled_wake
      vars:
        node_scheduled_wake_targets: "{{ wake_targets }}"
        node_scheduled_wake_bmc_username: "{{ wake_user }}"
        node_scheduled_wake_bmc_password: "{{ wake_password }}"
```

Run this role on the machine that issues IPMI requests. An enabled target needs a unique unit name,
a BMC endpoint, a schedule and credentials. Supply credentials through the role inputs or
`IDRAC_USERNAME` and `IDRAC_PASSWORD`. The service reads its password from a root-only file.

Targets without an override use the shared schedule. Missed triggers are never replayed.
Docker renders files without installing ipmitool or starting timers.

Set `node_scheduled_wake_enabled` to false to stop the listed timers.
Omitted targets lose their timer, service and credential files. The default empty list retires all managed wake timers.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

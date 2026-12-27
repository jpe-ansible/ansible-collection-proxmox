# lxc_features

Configure nesting features on selected local containers.

## Usage

```yaml
- name: Configure nesting features on selected local containers
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.lxc_features
      vars:
        lxc_features_service_vmids_from_tofu:
          example: 101
```

Only IDs reported by `pct list` are eligible. An empty map selects none.
The role compares the complete feature set without regard to order.
A change replaces that set and starts the container, stopping it first if running.
Docker hosts skip the container commands.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

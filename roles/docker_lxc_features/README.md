# docker_lxc_features

Configure nesting features for Docker containers.

## Usage

```yaml
- name: Configure nesting features for Docker containers
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.docker_lxc_features
      vars:
        containers_from_tofu:
          example: {vmid: 101, tags: [docker]}
```

The role selects guests tagged `docker` from both inventories. The `apps/` prefix
is reserved for `apps_containers_from_inventory`. Only local IDs are eligible.
A difference from the full token set replaces the features and starts the guest,
stopping it first if running. Docker hosts perform selection only.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

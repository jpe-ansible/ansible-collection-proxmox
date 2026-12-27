# pve_proxman_operator

Provision one operator from a play targeting exactly one writer. Install `hvac` on the controller.
Supply a dedicated group, user ID ending in `@pve`, HTTPS endpoint and non-root automation policy.
The token must have read, create and update capabilities on the exact KV v2 record.

## Usage

```yaml
- name: Provision an application operator
  hosts: "{{ cluster_writer }}"
  become: true
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.pve_proxman_operator
      vars:
        pve_proxman_operator_provision_node: "{{ cluster_writer }}"
        pve_proxman_operator_username: "{{ operator_id }}"
        pve_proxman_operator_group: "{{ operator_group }}"
        pve_proxman_operator_bao_url: "{{ vault_url }}"
        pve_proxman_operator_bao_token: "{{ vault_token }}"
        pve_proxman_operator_policy: "{{ publication_policy }}"
        pve_proxman_operator_path: "{{ operator_record }}"
```

The role uses a create-only write before cluster changes. It refuses an existing user without
a matching credential, direct user grants, unexpected groups and undeclared group roles.
It initializes disabled accounts through standard input and leaves enabled passwords alone.

The default roles grant system, datastore and pool audit at `/`, plus guest audit, power and
console access at `/vms`. Use dedicated role IDs when overriding `pve_proxman_operator_roles`.
The role reconciles their entire privilege sets before enabling the user.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

# pve_api_tokens

Manage one API token per consumer from a single cluster writer. Supply OpenBao access on the controller
and install `hvac` there. Grant read, create and update access only to the declared KV v2 records.

## Usage

```yaml
- name: Reconcile consumer access
  hosts: proxmox
  gather_facts: true
  become: true
  roles:
    - role: jacobpevans.proxmox.pve_api_tokens
      vars:
        pve_api_tokens_config_host: "{{ cluster_writer }}"
        pve_api_tokens_bao_addr: "{{ vault_url }}"
        pve_api_tokens_bao_token: "{{ vault_token }}"
        pve_api_tokens_consumers:
          - app: reader
            path: "{{ reader_record }}"
            field_prefix: reader
            certificate_field: reader_ca
```

The writer must be in the play. Each consumer supplies a user name, a path relative to
`pve_api_tokens_kv_mount` and a field prefix. The default user has the `PVEAuditor` role at
`/` and no password. Its token inherits the user privileges.

The role reuses a published token when its ID, secret and cluster entry agree.
Otherwise it replaces the unpublished token and merges the ID and secret into the record
using the version just read. A denied read stops the run. The optional cluster CA uses a
fresh read and a separate version check. Check mode reads current state without publishing.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

# llm_model_store_seed

Attach model stores and seed pinned model files.

## Usage

```yaml
- name: Attach model stores and seed pinned model files
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.llm_model_store_seed
      vars:
        containers_from_tofu: "{{ container_inventory }}"
        llm_model_catalog_models: "{{ pinned_models }}"
        llm_model_store_seed_models_by_hostname: "{{ guest_models }}"
```

Supply a catalog for selected guests. Each record needs `node`, `hostname`, `vmid` and
`models_mount_path`. A missing mount also needs `models_mount_storage`,
`models_mount_size` in GiB and `models_mount_read_only`. The role preserves protection
and restarts guests for pending changes. It keeps the lowest mount index and removes
only separately identified, empty surplus volumes after checking them twice.

A guest without a model list receives all catalog entries with `hf_repo`. For listed
guests the role removes undeclared GGUF files, preserving declared projectors and
other file types. Use pinned revisions. Tree entries require a full commit ID.
The role checks LFS digests or Git blob IDs before installing files.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

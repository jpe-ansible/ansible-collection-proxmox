# lxc_gpu_features

Restrict container GPU access to the published passthrough selection.

## Usage

```yaml
- name: Restrict container GPU access to the published passthrough selection
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.lxc_gpu_features
      vars:
        containers_from_tofu: "{{ container_catalog }}"
        lxc_gpu_features_gpu_passthrough_vmids_from_tofu: "{{ approved_ids }}"
        lxc_gpu_features_service_vmids_from_tofu: "{{ service_ids }}"
        lxc_gpu_features_map:
          example: {dri: true, kfd: true}
```

The ID list must match every `gpu-passthrough` entry. Each node admits at
most one serving guest, one `llm-gpu-small` guest and one `llm-gpu-classify`
guest. A classifier also tagged small counts as a classifier.

The role checks untagged configurations before granting access. It permits the
TUN device and refuses other character device grants. Only changed running
guests reboot. Explicit handoff requires a local candidate and verifies that
the previous guest has stopped before changing access.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

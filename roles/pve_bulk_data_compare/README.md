# pve_bulk_data_compare

Compare two ZFS datasets without creating snapshots. The role is disabled by default.
Run it once on the declared source with permission to inspect both nodes, change dataset readonly
properties and publish evidence. Both manifest directories must use the same declared export.

## Usage

```yaml
- name: Compare two datasets
  hosts: "{{ pve_bulk_data_compare_source_node }}"
  become: true
  gather_facts: false
  serial: 1
  roles:
    - role: jacobpevans.proxmox.pve_bulk_data_compare
      vars:
        pve_bulk_data_compare_enabled: true
```

Supply the source, target and evidence inventory keys, dataset names, mount paths, shared manifest export,
manifest directories, root-only evidence directory and a unique run ID. Keep output paths outside the compared trees.
List every writer VMID in `pve_bulk_data_compare_media_writer_cts`. If there are none, supply an empty list
and explicitly set `pve_bulk_data_compare_no_media_writer_cts: true`.

The role checks pool and writer state, freezes writable datasets and records source-only, target-only, metadata
and content differences as JSON Lines. Differences fail the comparison. Cleanup restores and checks both
the value and source of each readonly property. The commands require ZFS, Python 3 and the Proxmox CLI.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

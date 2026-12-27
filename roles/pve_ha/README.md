# pve_ha

Manage Proxmox high availability (HA) from one selected writer. Run the play against the whole cluster.
The default refuses operation. Supply the writer and guest declarations before enabling it.

## Usage

```yaml
- name: Apply declared HA membership
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_ha
      vars:
        pve_ha_enabled: true
        pve_ha_config_host: "{{ cluster_writer }}"
        pve_ha_ct_hostnames: "{{ managed_containers }}"
        pve_ha_anti_affinity_groups: "{{ placement_groups }}"
```

Supply `containers_from_tofu`, `vms_from_tofu`, `cluster_nodes_from_tofu` and `node_storage_from_tofu`
for the selected scope. Container records use `ansible_pct_vmid`, VM records use `vmid`.
Include `node`, `datastore`, tags, VM disk interfaces and each singleton's `ha_replication_target`.
Specify CPU vendors for VM pairs when peer facts are unavailable.

See [guest classes](docs/ha-classes.md) and [shutdown policy](docs/shutdown-policy.md).
The writer reconciles resources and rules. Each source node reconciles its own replica jobs.
The role admits current and planned relocation only with matching live evidence.
It verifies enabled replication against the strict rules, including in check mode.

Use `tier0_resources`, `replication_jobs` and `replication_apply` in that order for recovery
with the same inventory. Delegate the first entry point to the writer. For read-only admission,
`relocation_preflight` consumes the cluster and disk reports described in the argument specification.

Cloud-init cleanup requires explicit enablement and a list of local non-shared storage IDs.
Check mode reports candidates. Ownership, locks, attachments and activity are checked before removal.
After a partial failure, inspect live placement, fencing and replication before retrying.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

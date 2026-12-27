# quorum_guard

Waits for every expected vote of the cluster and fails when the cluster cannot lose `quorum_guard_min_headroom` votes.

## Usage

```yaml
- name: Use quorum_guard
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.quorum_guard
      vars:
        quorum_guard_min_headroom: 1
```

For upgrades, use the default entry point. It waits for a quorate cluster with every expected vote present.

## Routine convergence

```yaml
- name: Report configured vote headroom
  hosts: proxmox
  become: true
  tasks:
    - name: Check the configured margin
      ansible.builtin.import_role:
        name: jacobpevans.proxmox.quorum_guard
        tasks_from: converge
```

`converge` reads Corosync's highest expected vote count and subtracts one vote per name in
`pve_quorum_guard_powered_off_voters`, then subtracts the quorum threshold. It reports the result before checking
`pve_quorum_guard_min_headroom`. Unknown names and unreadable vote counts fail the check.

This measures configured capacity. An unexpected absence does not reduce this calculation. Use the default entry point to require live membership.
The routine check skips Docker and can be disabled with `pve_quorum_guard_enabled: false`. Both entry points run read-only probes in check mode.

See [meta/argument_specs.yml](meta/argument_specs.yml) for both sets of inputs.

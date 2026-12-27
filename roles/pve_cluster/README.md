# pve_cluster

Creates a Proxmox VE cluster on its declared primary and joins secondary
members with `community.proxmox.proxmox_cluster`. The module checks existing
membership before it creates or joins. A membership change cannot be undone
by reverting a playbook.

## Usage

Run the primary play first. Join one member at a time after the primary
reports quorum. Keep the same member list and primary across both plays.
Supply `pve_cluster_enabled: true` only for a deliberate formation run.

```yaml
- name: Create the cluster and verify quorum
  hosts: pve_cluster_members
  gather_facts: true
  become: true
  any_errors_fatal: true
  roles:
    - role: jacobpevans.proxmox.pve_cluster
      when: inventory_hostname == pve_cluster_primary_host

- name: Join secondary members in sequence
  hosts: pve_cluster_members
  gather_facts: true
  become: true
  any_errors_fatal: true
  serial: 1
  roles:
    - role: jacobpevans.proxmox.pve_cluster
      when: inventory_hostname != pve_cluster_primary_host
```

## Inputs and guards

The role refuses to run by default. Each target must appear in
`pve_cluster_member_hosts`. Set `pve_cluster_primary_host` in inventory.
`pve_cluster_role` resolves to `primary` on that member and `secondary`
elsewhere. The primary needs `pve_cluster_name`. A secondary needs the
verified `pve_cluster_fingerprint` and `pve_cluster_master_ip`, which
defaults to the primary's connection address.

`pve_cluster_link0` defaults to the member's connection address.
Set `pve_cluster_link1` for a second Corosync link. Docker runs the
membership and primary-name checks without calling the API or joining.
On the primary, the role requires quorum and a readable Corosync configuration
without `two_node` or `expected_votes` overrides.

## API access

Install the pinned `community.proxmox` collection, `proxmoxer` and `requests`
where the modules run. Point `pve_cluster_api_host` at the member being
configured. It defaults to `PROXMOX_VE_HOSTNAME` or that member's connection
address. `pve_cluster_api_user` defaults to `PROXMOX_VE_USERNAME` or `root@pam`.
Supply `pve_cluster_api_token_id` and `pve_cluster_api_token_secret` together
through protected variables or the corresponding `PROXMOX_VE_TOKEN_ID` and
`PROXMOX_VE_TOKEN_SECRET` settings. `pve_cluster_api_validate_certs` defaults
to true unless `PROXMOX_VE_INSECURE` is enabled.

For a new join, the module also needs the primary password. Supply
`master_api_password` through protected module defaults for
`community.proxmox.proxmox_cluster` or use the module's API password fallback.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all role inputs.

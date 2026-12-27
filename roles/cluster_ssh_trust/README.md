# cluster_ssh_trust

Seed root's known hosts by name and management address. Run on trusted networks with gathered facts.
The role adds scanned keys without removing old ones. It does not manage key pairs.

## Usage

```yaml
- name: Maintain cluster SSH trust
  hosts: pve_cluster_members
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.cluster_ssh_trust
      vars:
        cluster_ssh_trust_peers: "{{ groups['pve_cluster_members'] }}"
```

Set `cluster_ssh_trust_enabled` to false to disable management. Outside Docker the role requires peers
and scan targets. It fails if no scan returns keys. The peer list defaults to the inventory group above.
The role excludes peers lost during the play from address verification and reports them.
It keeps peers outside the play limit eligible for verification.

If the node's key is missing from shared authorization, the role runs `pvecm updatecerts --force`,
restarts the proxy and daemon, then verifies membership and the served certificate.
It checks noninteractive root SSH to each remaining peer address. Docker only prepares the SSH directory.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

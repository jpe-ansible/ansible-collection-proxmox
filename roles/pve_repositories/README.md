# pve_repositories

Enable the no-subscription Proxmox and Ceph sources, disable the enterprise source and leave Debian sources alone.
The role uses the gathered distribution release and `pve_repositories_keyring`.
Set `pve_repositories_manage` to false to leave all files and templates untouched.

## Usage

```yaml
- name: Configure package sources
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_repositories
      vars:
        pve_repositories_ceph_release: squid
        pve_repositories_ct_templates: []
```

For HTTP downloads, the apt hook tries `pve_repositories_apt_proxies` in order, then returns DIRECT.
The default probe port is 3142. Override it with `pve_repositories_apt_proxy_default_port`.
An empty list removes the managed proxy configuration and hook.
The role refreshes the appliance index only for missing templates. The default list uses
`ct_template_from_tofu` when supplied and is empty otherwise.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

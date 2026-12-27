# hba_storcli

Queries physical drives with `perccli64` and fails if a reported drive is outside the accepted passthrough states.
The role skips Docker and nodes without a matching PCI controller. It never changes the array.

## Usage

```yaml
- name: Verify physical drive passthrough
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.hba_storcli
      vars:
        hba_storcli_controller_index: 0
        hba_storcli_acceptable_states: [JBOD, UGood]
```

Install `lspci` before running the role. It uses the first existing executable in
`hba_storcli_binary_search_paths`. Otherwise it installs the staged Debian package in
`hba_storcli_package_path` or downloads the pinned vendor archive and checks its SHA-256 digest.
Change the version, checksum and package member together after verifying the vendor release.

An empty drive list provides no evidence about drive mode. Check the controller index and the returned list.
See [meta/argument_specs.yml](meta/argument_specs.yml) for every input.

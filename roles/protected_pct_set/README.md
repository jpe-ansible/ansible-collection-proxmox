# protected_pct_set

Runs one `pct set` on a container and keeps its protection: protection is lifted for that call only and restored afterwards.

## Usage

```yaml
- name: Use protected_pct_set
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.protected_pct_set
      vars:
        protected_pct_set_vmid: 101
        protected_pct_set_option: --mp0
        protected_pct_set_value: local:subvol-101-disk-1,mp=/data
```

The role reports a change on every run and fails when `pct set` fails. A container that was not protected stays unprotected. `protected_pct_set_vmid`,
`protected_pct_set_option` and `protected_pct_set_value` have no default, so the role fails without them.

Every variable is described in [meta/argument_specs.yml](meta/argument_specs.yml); the script the role runs is in [defaults/main.yml](defaults/main.yml).

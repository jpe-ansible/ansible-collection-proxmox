# idrac_kiosk

Display console viewers side by side in Chromium under Cage. Enable the role only on a physical host
with a working display and graphics stack. Gather service and virtualization facts first.

## Usage

```yaml
- name: Display console viewers
  hosts: host.example.com
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.idrac_kiosk
      vars:
        idrac_kiosk_enabled: true
        idrac_kiosk_consoles:
          - label: Primary console
            url: https://host.example.com/primary
          - label: Secondary console
            url: https://host.example.com/secondary
```

The default `idrac_kiosk_url` opens `index.html` in `idrac_kiosk_data_dir`. The generated page
requires at least one labeled viewer. A custom URL works with an empty list. Use viewer URLs without
credentials because the landing page and systemd unit are readable by local users.
Each open viewer can consume a console session.

The service runs as `idrac_kiosk_user` with a temporary browser profile and bounded restarts.
The role leaves package sources unchanged and avoids installing conflicting graphics firmware.
It disables power-key actions while the kiosk owns the console.

The role defaults to disabled. On physical systemd hosts, disabling stops and disables the unit
and removes the managed power-key override. Packages and the account remain installed.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

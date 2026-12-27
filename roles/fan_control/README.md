# fan_control

Install CoolerControl on Debian 13 and apply a caller-selected mode to detected fan channels.

## Usage

```yaml
- name: Configure CoolerControl profiles and boot activation
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.fan_control
      vars:
        fan_control: false
```

Set `fan_control` to true only on the selected nodes. Provide the local API URL, OpenBao endpoint,
KV v2 mount and path, and a read token. The controller needs `hvac` and `community.hashi_vault`.
The role reads the `fan_control_write_token` field and stores a root-only authorization header for boot.
Credential publication is a separate caller operation.

The default `raised` mode requires both curves, the function and profile identifiers, CPU temperatures and a single GPU temperature source.
It sets all controllable channels to full duty while saving the benchmark mode before activating the selected mode.
`benchmark-100` leaves them at full duty. Both modes require controllable board channels and reject partially controllable sets.

Check mode still reads the secret. When installation is pending it stops before querying the daemon.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

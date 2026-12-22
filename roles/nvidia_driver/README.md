# nvidia_driver

Installs one exact version of the NVIDIA open kernel driver with DKMS, and creates its device nodes at boot.

## Usage

```yaml
- name: Use nvidia_driver
  hosts: proxmox
  roles:
    - role: jacobpevans.proxmox.nvidia_driver
      vars:
        nvidia_driver_version: "595.91.07"
```

The new driver runs after a restart, which this role leaves to the caller.

Every variable is described in [defaults/main.yml](defaults/main.yml).

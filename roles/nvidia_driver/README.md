# nvidia_driver

The default entry point requires `nvidia_driver_enabled: true` to install the driver.
It checks the PCI vendor, pins the driver dependencies and installs headers for the running kernel.
It verifies the DKMS module for that release and leaves reboot and kernel selection to the caller.

## Usage

```yaml
- name: Install the driver on opted-in nodes
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.nvidia_driver
      vars:
        nvidia_driver_enabled: true
        nvidia_driver_version: "595.91.07"
```

Keep guest libraries on the same version. If nouveau is loaded, restart during a maintenance window.
After boot, check for the device files including `/dev/nvidia-uvm` before running `nvidia-smi`.
The device unit runs before guests. Only explicitly listed `nvidia_driver_dkms_versions_to_remove`
are removed across kernels.

## Optional settings

Set `nvidia_driver_power_limit_w` within every device's range. The role checks the live value within one watt.
Removing the cap removes the managed unit and leaves the live value alone.
Set `nvidia_driver_graphics_clock_max_mhz` to a supported positive integer. Removing the setting
also resets the clock when the module is loaded and the managed unit exists.

GPU Burn and nvbandwidth builds are disabled by default. Supply the CUDA path, compute capability,
build directories and additional packages for enabled tools. The defaults pin both source revisions.

## Upgrade entry point

The collection's `upgrade` role calls `tasks_from: upgrade` to retain its existing header metapackage,
repository settings and combined boot unit. Use only one driver workflow per node.

The Docker scenario checks rendered files and check mode. Driver installation, hardware detection and
live limits require a physical device.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

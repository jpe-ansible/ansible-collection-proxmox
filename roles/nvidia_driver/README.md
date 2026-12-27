# nvidia_driver

The default entry point installs one exact version of the open kernel driver with the header
metapackage and one boot unit for device nodes and the power limit. The `upgrade` role calls it.

The entry point `host` requires `nvidia_driver_enabled: true` to install the driver.
It checks the PCI vendor, pins the driver dependencies and installs headers for the running kernel.
It verifies the DKMS module for that release and leaves reboot and kernel selection to the caller.
Use only one of the two entry points per node.

## Usage

```yaml
- name: Install the driver on opted-in nodes
  hosts: proxmox
  become: true
  gather_facts: true
  tasks:
    - name: Manage the host driver
      ansible.builtin.include_role:
        name: jacobpevans.proxmox.nvidia_driver
        tasks_from: host
      vars:
        nvidia_driver_enabled: true
        nvidia_driver_version: "595.91.07"
```

Keep guest libraries on the same version. If nouveau is loaded, restart during a maintenance window.
After boot, check for the device files including `/dev/nvidia-uvm` before running `nvidia-smi`.
The device unit runs before guests. Only explicitly listed `nvidia_driver_dkms_versions_to_remove`
are removed across kernels.

## Optional settings of `host`

Set `nvidia_driver_power_limit_w` within every device's range. The role checks the live value within one watt.
Removing the cap removes the managed unit and leaves the live value alone.
Set `nvidia_driver_graphics_clock_max_mhz` to a supported positive integer. Removing the setting
also resets the clock when the module is loaded and the managed unit exists.

GPU Burn and nvbandwidth builds are disabled by default. Supply the CUDA path, compute capability,
build directories and additional packages for enabled tools. The defaults pin both source revisions.

# pve_full_system_stress

Schedule selected memory, CPU, storage, GPU and combined stages or report a previous run.

## Usage

```yaml
- name: Run bounded stress stages with hardware and workload guards
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_full_system_stress
      vars:
        pve_full_system_stress_mode: status
        pve_full_system_stress_run_id: "{{ stress_run_id }}"
```

The role uses the `never` tag. Select `--tags pve_full_system_stress` explicitly.
For status, provide the returned run ID and the same stage selection used at start.

## Starting a run

Set `pve_full_system_stress_mode` to `start` on a deliberately selected target.
Provide the ZFS pool in `pve_full_system_stress_rpool` and the GPU container map in `lxc_gpu_features_nvidia_vmids_from_tofu`.
GPU and combined stages also require an absolute `pve_full_system_stress_gpu_burn_dir` or `nvidia_driver_gpu_burn_dir`.
Use a nonempty subset of `[memory, cpu, storage, gpu, combined]` in that order. Memory must run longest when selected.
Storage requires at least five minutes, a dedicated mounted dataset and ten percent free capacity after allocation.

The default `smoke` and optional `full` profiles specify 16 and 120 minutes of stage time respectively.
Review the [defaults](defaults/main.yml) for the tools, timings and telemetry thresholds.
Each stage runs in a transient systemd service with its own runtime limit. An atomic lock excludes concurrent campaigns.

The role checks the pool, serving guests, NVMe, SMBIOS, EDAC and kernel events before dispatch.
The supervisor rechecks hardware telemetry and serving activity and cancels later stages on failure.
Status reports stage selection, unit states, journal events, temperatures and error counters.
Wait for `event=campaign_end` and check the outcome before starting another campaign.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

## Local verification

Run from the collection root. The fixtures use temporary files and simulated hardware commands.

```shell
ANSIBLE_ROLES_PATH=roles ansible-playbook -i localhost, tests/pve_full_system_stress/guards.yml
python3 -m pytest -q tests/pve_full_system_stress
```

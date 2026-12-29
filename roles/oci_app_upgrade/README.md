# oci_app_upgrade

Replace an OCI container image while keeping its storage-backed data volumes.
The disposable root disk is replaced. Put durable data on the backed-up mounts.

## Usage

```yaml
- name: Upgrade the requested containers
  hosts: proxmox
  gather_facts: true
  become: true
  serial: 1
  max_fail_percentage: 0
  roles:
    - role: jacobpevans.proxmox.oci_app_upgrade
      vars:
        oci_app_upgrade_backup_storage: "{{ archive_storage }}"
        oci_app_upgrade_ntfy_url: "{{ failure_topic }}"
        oci_app_upgrades: "{{ requested_images }}"
```

Run against all possible owners. The role requires full votes and a single-node batch.
For HA-managed or replicated containers supply `pve_ha_enabled`, `pve_ha_config_host` and
the [HA declarations](../pve_ha/README.md) including commissioned nodes and storage.
Confirm strict rules and replica coverage before applying.

## Input

`oci_app_upgrades` has no default. Pass it as extra vars (for example
`-e @request.yml`). Each entry requires all fields except `migrates_data`.

| Key | Meaning |
| --- | --- |
| `vmid` | The CT. It must exist exactly once cluster-wide as an LXC. |
| `image` | The OCI image reference, for the record. |
| `template` | The storage volid of the new OCI template, for example `local:vztmpl/<name>.tar.zst`. |
| `current_template` | The volid the CT runs now. A rescue rebuilds the CT from it. |
| `health_url` | The application health URL. It must return 200 within the window. |
| `migrates_data` | `true` when the new image migrates its data at the first start. Default `false`. |

An entry whose `template` equals `current_template` is reported and skipped.
The role does not pull templates; both must already be on their storages.

## Dry run

`oci_app_upgrade_dry_run` defaults to `true`. A dry run reads state only and
prints the planned actions per CT. Check mode behaves the same way. Applying
needs `-e oci_app_upgrade_dry_run=false` explicitly.

## Procedure per CT

1. Preflight, read-only. The CT is present on this node, unlocked, has no
   `unusedN` volume and no snapshot other than `current`. Every `mpN` is a
   storage volume flagged `backup=1`. The holder VMID is free cluster-wide. The
   PBS storage and both templates exist.
2. `vzdump` to the PBS storage in snapshot mode. This is the last-resort
   archive. The rescue never restores from it.
3. Remove the CT from HA (`ha-manager remove ct:<vmid>`). Delete its
   replication jobs (`pvesr delete <vmid>-<n>`).
4. `pct shutdown` with `--forceStop 0`. Record the `pct config` and its digest.
5. Create a stopped holder CT at `oci_app_upgrade_holder_vmid_base` plus the
   request index. Lift protection if set. Move every `mpN` to the holder with
   `pct move-volume`.
6. `pct destroy <vmid> --purge`. Only the disposable root disk remains.
7. `pct create` from the target template with the recorded keys in
   `oci_app_upgrade_create_keys` and every `netN`. Move each `mpN` back to the
   same slot. Destroy the holder once it owns no `mpN` or `unusedN` volume.
   Restore protection.
8. Start if the CT was running. Restore replication before HA with
   `pve_ha` so relocation admission can check the enabled replica.
9. Wait for `health_url` to return 200, 60 attempts ten seconds apart.

Every step reads the live state first and checks it. Each `move-volume` is
followed by an assertion that the moved volume keeps its mount options.

## Rescue

A failure during or after backup triggers a notice to the configured topic.
Recovery uses live state even if the notice fails.

- If the CT was never destroyed, its volumes move back to it. The holder is
  removed once empty. Protection is restored, the CT is started if it was
  running, and HA and replication are re-applied.
- If the CT is missing or its destroy had started, it is rebuilt from
  `current_template` with the recorded configuration. The volumes move back and
  HA and replication are re-applied.

- If the request sets `migrates_data` and the new image has started, nothing is
  rebuilt. The new image stays, and the notice asks for a repair or a restore of
  the archive.

The run then stops at that CT. The rescue keeps data mounts and can replace the root disk.

If the recovery itself fails, a second ntfy notice says so, and the run stops
for manual action. HA and replication may still be removed at that point.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

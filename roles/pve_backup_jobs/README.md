# pve_backup_jobs

Reconcile scheduled backup jobs and container backup flags.

## Usage

```yaml
- name: Reconcile scheduled backup jobs and container backup flags
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.pve_backup_jobs
      vars:
        pve_backup_jobs_manage: false
        pve_backup_jobs_jobs: []
```

Set `pve_backup_jobs_config_host` to the single writer. Define the storage ID,
server, backup node, storage nodes and a KV v2 path before enabling management.
The controller needs the KV client library and read access to `PBS_TOKEN_ID`,
`PBS_TOKEN_SECRET`, `PBS_FINGERPRINT` and `PBS_DATASTORE`.

Each job needs `id`, `storage`, `schedule` and exactly one of `pool`, `all`,
`names` or `tags`. Only name and tag selections may omit `node`.
The guest map supplies IDs for selections, exclusions and backup server protection.
Jobs default to disabled. The default retention is `keep-all=1`.
Only enable `pve_backup_jobs_prune_unmanaged` with a complete job list.
An empty list never reconciles jobs.

Mount flags are independent. Supply the selected guest keys and the explicit
list of IDs to exclude. Every other local writable mount without a backup
flag receives `backup=1`. Existing flags and read-only mounts remain unchanged.
Verify archive contents after the next guest stop.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

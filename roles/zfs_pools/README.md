# zfs_pools

Manages ZFS datasets, quotas, exports, boot settings and Proxmox VE storage registrations.
Run on nodes with ZFS tools and the Proxmox storage commands installed.

## Usage

```yaml
- name: Reconcile storage on an existing pool
  hosts: proxmox
  gather_facts: true
  become: true
  roles:
    - role: jacobpevans.proxmox.zfs_pools
      vars:
        zfs_pools_map:
          tank:
            register: true
            content: [images, rootdir]
            datasets:
              guests:
                quota: 1T
                properties:
                  compression: zstd
                pvesm_id: guest-storage
                sparse: true
```

Pass a pool map directly or supply `pools` and optional `module_params` through
`zfs_pools_config` or `zfs_pools_from_tofu`. The caller combines any shared and node-specific declarations.
See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

## Pool creation and boot

**Pool creation can destroy data.** It requires both `zfs_pools_allow_create: true` and a nonempty list of
devices under that pool's name in `zfs_pools_devices`. Verify the stable device paths and the optional
`raid` layout before enabling creation. A missing pool selected for registration fails with creation disabled.
The role does not destroy pools or remove datasets.

Use `pool_properties` for pool settings and `topology` with `type`, `width` and optional `ashift` to check the layout.
Import policy sets the cache file and enables the boot units without starting them. Set
`zfs_pools_manage_import: false` to leave that policy alone. Module settings update the boot configuration,
refresh boot images on change and apply writable parameters at runtime.

The role discovers the root filesystem with `findmnt` unless `zfs_pools_root_dataset` is set.
A ZFS root reserves 6G by default, even with an empty pool map. An unresolved root fails the run.
Set `zfs_pools_bulk_pool_name` to select a declared pool for node-local datasets.
An explicit `zfs_pools_bulk_node_parent_dataset` must be on that pool.
The role skips creation over symlinks, files and nonempty directories.

## Datasets and access

- Supply a quota for each dataset. The string `none` removes the limit. Use canonical strings for other properties.
- Set `apps_storage_create_only: true` to apply quota and properties only at creation.
  Supply parents before children. Snapshot policy and replication coverage belong to the caller.
- Set `nfs_export` to the exact scoped `sharenfs` options. Children can inherit this setting.
  Optional `nfs_export_permissions` requires a mounted directory, explicit `owner`, `group` and a four-digit
  octal `mode`. The export restriction applies before directory permissions change.
- Use `pvesm_id` to register a dataset separately. Pool and dataset registrations honor `content` and
  reconcile an explicit `sparse` setting. Registration uses `proxmox_node_name` or the inventory name.
- Use `zfs_pools_vm_disk_properties` for existing guest disks. Missing datasets are recorded in
  `zfs_pools_vmdisk_missing`. Reservations that exceed available parent space are recorded in
  `zfs_pools_reservation_deferred` with the shortfall in bytes. Quotas still apply.

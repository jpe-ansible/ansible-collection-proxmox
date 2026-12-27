# media_lxc_features

Reconcile media container mounts, access and device mappings.

## Usage

```yaml
- name: Reconcile media container mounts, access and device mappings
  hosts: proxmox
  become: true
  gather_facts: true
  roles:
    - role: jacobpevans.proxmox.media_lxc_features
      vars:
        media_lxc_features_service_vmids_from_tofu:
          library: 101
        media_lxc_features_map:
          library:
            keyctl: true
            mounts:
              - {src: /srv/library, dst: /library, ro: true}
```

Supply a complete, ordered `mounts` list per selected service. Its order determines
the mount slots. An explicit empty list removes all bind slots. The role skips
absent guests and missing sources. A mount with `owner_user` or both `owner_uid`
and `owner_gid` seeds an empty config directory from the running guest before
attachment. It maps the owner and makes the directory readable for backups.

Supply `media_lxc_features_data_root`, `media_lxc_features_data_group` and
`media_lxc_features_data_gid` together for shared data. Enable `data_idmap` to
pass that GID through. The role can also merge `keyctl`, grant `tun` and mount
declared NFS exports. A change restarts a running guest or starts a stopped one.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

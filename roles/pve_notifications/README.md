# pve_notifications

Creates or updates one ntfy webhook and adds missing event matchers with `pvesh`.
Existing matchers and unrelated endpoints remain in place. The defaults route backup errors,
fencing, replication and package updates.

## Usage

```yaml
- name: Route cluster notifications from a single selected member
  hosts: proxmox
  gather_facts: true
  become: true
  roles:
    - role: jacobpevans.proxmox.pve_notifications
      vars:
        pve_notifications_config_host: "{{ notification_writer }}"
        pve_notifications_ntfy_url: "{{ notification_topic_url }}"
```

Supply one inventory name consistently across the play and include that member in the selected hosts.
Supply the full topic URL on the writer. Use a URL without embedded credentials.
The compatibility input `pve_notifications_ntfy_token` does not authenticate requests.

The API receives an encoded message body and ASCII title template. Proxmox VE expands both at delivery.
Set `pve_notifications_enabled: false` to leave existing routing unchanged.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

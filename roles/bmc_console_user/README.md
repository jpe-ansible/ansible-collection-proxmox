# bmc_console_user

Reconcile restricted virtual console accounts from the Ansible controller. Install Remote RACADM,
`pexpect` and `hvac` there. No targets are configured by default. Disabled targets need no credentials.

## Usage

```yaml
- name: Manage console accounts
  hosts: localhost
  connection: local
  gather_facts: false
  roles:
    - role: jacobpevans.proxmox.bmc_console_user
      vars:
        bmc_console_user_bao_addr: "{{ vault_url }}"
        bmc_console_user_bao_token: "{{ vault_token }}"
        bmc_console_user_admin_username: "{{ admin_login }}"
        bmc_console_user_admin_password: "{{ admin_password }}"
        bmc_console_user_targets:
          - name: console
            enabled: true
            path: "{{ console_record }}"
            user_index: 16
            fields: {host: endpoint, user: login, password: password}
```

Each enabled target supplies the field names in its own KV v2 record. The role inspects all 16 slots,
keeps an existing match and otherwise selects the preferred free slot or the last free slot.
It refuses ambiguous matches and a full controller without a match.

The defaults grant login and console redirection, deny IPMI access and disable serial over LAN.
RACADM receives admin credentials at prompts and reads the console password from a temporary
mode `0600` file. The role removes the file even after failure. Set `bmc_console_user_reset_password`
only for an attended rotation. Normal runs keep the password of an enabled account.

See [meta/argument_specs.yml](meta/argument_specs.yml) for all inputs.

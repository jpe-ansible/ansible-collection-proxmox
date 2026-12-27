# Shutdown policy

An empty `pve_ha_shutdown_policy` leaves cluster options untouched.
Set `freeze` to keep HA guests on the shutting-down node until it returns.
Choose `migrate` only after verifying relocation for every affected guest.
Proxmox also supports `conditional` and `failover`.

When managing this setting, the role removes a legacy top-level key and writes
`ha.shutdown_policy` through the cluster options API only if it differs.

# HA guest classes

Select containers and VMs by name or the `ha-managed` tag.
An application peer belongs to an anti-affinity group with a name and a list of hostnames.
Set `pve_ha_consensus_tag` and `pve_ha_consensus_group` to derive the group's voters.
An empty tag result keeps the declared members. A nonempty result below the quorum floor fails by default.

An immovable guest needs a reason in `pve_ha_immovable_guests`. It must belong to the managed set
and cannot also claim protection from a peer. Home pins limit recovery to a commissioned node.

Every remaining singleton needs a replica. Before raising a relocation limit, prepare the replica,
verify strict node affinity and confirm that every required disk participates.
A suspended or disabled job cannot establish relocation eligibility. A running or enabled
job with target drift requires operator review. Only an idle disabled job on its declared source
can be automatically retargeted. Review the plan for broken jobs before applying changes.

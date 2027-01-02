# Changelog

## [0.13.5](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.13.4...0.13.5) (2027-01-02)


### Bug Fixes

* **upgrade:** ignore package locks inside containers ([#72](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/72)) ([ebab215](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/ebab215fe6d589af63628b296092df192e6bbfff))

## [0.13.4](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.13.3...0.13.4) (2027-01-02)


### Bug Fixes

* **upgrade:** let the package step finish when the job is cut ([#70](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/70)) ([2be5468](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/2be5468fde525e44f95cb8a25dc9a83be5712ac1))

## [0.13.3](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.13.2...0.13.3) (2027-01-02)


### Bug Fixes

* **upgrade:** refresh the package lists in a check run too ([#68](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/68)) ([736de1b](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/736de1b9d6de563cb7ace06384f95a2ab37c59af))

## [0.13.2](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.13.1...0.13.2) (2027-01-02)


### Bug Fixes

* **upgrade:** refuse to start on a held, broken or locked package state ([#65](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/65)) ([feb50f5](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/feb50f55d8408207cb14d0594d5b6c7a3efadbe9))

## [0.13.1](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.13.0...0.13.1) (2027-01-01)


### Bug Fixes

* **upgrade:** do not count a run stopped before it started as busy ([#61](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/61)) ([c38a9b6](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/c38a9b69774e2454016ebe2e8e5d2f9e3ab55918))
* **upgrade:** restart only for a kernel, microcode, listed package or driver change ([#63](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/63)) ([4f09de4](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/4f09de4fc3b8377aee5c4f7036ba4272d4e3ec09))

## [0.13.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.12.3...0.13.0) (2026-12-31)


### Features

* **snapshot:** expire snapshots by name prefix and age ([#59](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/59)) ([6ca1bf2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/6ca1bf211b6d3e4826125f3eddb171e207b37c3f))

## [0.12.3](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.12.2...0.12.3) (2026-12-30)


### Bug Fixes

* **pve_ha:** recognise a replication job by guest and target ([#56](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/56)) ([a926e45](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/a926e4595c5f168c9d4346dbaed61d29672ddf60))

## [0.12.2](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.12.1...0.12.2) (2026-12-29)


### Bug Fixes

* **fan_control:** install CoolerControl 5.2.1 ([#54](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/54)) ([5e4f1d0](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/5e4f1d0ab63a931d8f516977fdb2cbc1e5b2ae90))

## [0.12.1](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.12.0...0.12.1) (2026-12-29)


### Bug Fixes

* **upgrade:** leave the own Semaphore task out of the idle gate ([#52](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/52)) ([4c9a9c2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/4c9a9c2ab031f795e5e30b8195cc8d6003a2693d))

## [0.12.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.5...0.12.0) (2026-12-29)


### Features

* **oci_app_upgrade:** keep a new image that migrated its data ([#48](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/48)) ([77b4edf](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/77b4edf52d2878d9320b2354d64995dd20ffc2a8))
* **upgrade:** report a needed restart instead of restarting ([#47](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/47)) ([ad30155](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/ad30155c845bc54e75bfcb511d45e40a25a0748b))

## [0.11.5](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.4...0.11.5) (2026-12-29)


### Bug Fixes

* **pve_config_backup:** keep the health-check address out of curl's arguments ([#49](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/49)) ([474a62b](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/474a62be3d094befbae0331697e3dc00b5d0b04f))

## [0.11.4](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.3...0.11.4) (2026-12-29)


### Bug Fixes

* **bmc_console_user:** set the password until the account is enabled ([#45](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/45)) ([0086ec2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/0086ec21d1206497fd235d1ced91172bec0d0387))

## [0.11.3](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.2...0.11.3) (2026-12-29)


### Bug Fixes

* **evacuation:** refuse a source volume with a mount below it ([#42](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/42)) ([6c3561e](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/6c3561e2da607c303f19c50f4d4d55bb72661fdf))
* **pve_ha:** report a change when an enforced setting differs ([#43](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/43)) ([8c29487](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/8c29487cf6275dc49de70852f86919a431dbbe3c))
* stop when a unit, a report or a pool property is missing ([#41](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/41)) ([705b014](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/705b014fe48493ea6437010293ca9990e199adff))

## [0.11.2](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.1...0.11.2) (2026-12-29)


### Bug Fixes

* **galaxy:** ship only the files of the collection ([#39](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/39)) ([a75b7de](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/a75b7dee45064b6526caeeafd4fc05d5218cbfdf))

## [0.11.1](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.11.0...0.11.1) (2026-12-29)


### Bug Fixes

* **proxmox:** act only on node reports and HA status that were read ([#37](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/37)) ([0ff00a2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/0ff00a26c9f3a62028f4d078c4bae718323f86d8))

## [0.11.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/0.10.0...0.11.0) (2026-12-27)


### Features

* add access and console roles ([#35](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/35)) ([2ed8a4a](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/2ed8a4a47407200c31f486ed82b5ee9dfc87cbf8))
* add disk inventory and routine quorum headroom ([#28](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/28)) ([c1fde4d](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/c1fde4dc4855cd2e519f70a55361ab29d35a7c03))
* add guest power, comparison and evacuation roles ([#29](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/29)) ([be41e53](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/be41e53b02958485aa20f0e167a39a0f9dfab694))
* add network, cluster, HA and upgrade roles ([#32](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/32)) ([7a9b077](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/7a9b077fa27307a7091b39bbdd2ec567d84207f3))
* add power, cooling, container and backup roles ([#31](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/31)) ([bef9eb6](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/bef9eb6d784af1a943e85f0bc1f38a2caaddf9d1))
* add storage, configuration backup and notification roles ([#30](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/30)) ([84d8690](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/84d8690d4a41a6f3b03ddb27995886590ca04f78))


### Bug Fixes

* tag releases without a prefix ([#33](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/33)) ([0b71d13](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/0b71d134123daea0c31b1372cf76b4825c74bfe0))

## [0.10.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.9.0...v0.10.0) (2026-12-25)


### Features

* meet the Ansible collection requirements ([#26](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/26)) ([c464de2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/c464de23b3a64a237aff4556637907e0defe5c3d))

## [0.9.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.8.0...v0.9.0) (2026-12-25)


### Features

* **hardware_facts:** add the hardware facts and protected pct roles ([#23](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/23)) ([2574252](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/25742529561dc0ce76fedcf80b7cc5f137787ed6))

## [0.8.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.7.0...v0.8.0) (2026-12-25)


### Features

* describe the arguments of upgrade ([#21](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/21)) ([6dcd4d9](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/6dcd4d9544a185fdaa2db128f2120f30fa253428))

## [0.7.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.6.1...v0.7.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-435b231f6967a3f9 ([8cbaeec](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/8cbaeecec20cb4219572aa8b1f716bee2a3c28fa))
* describe the arguments of repositories and quorum_guard and snapshot and nvidia_driver ([#19](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/19)) ([8cbaeec](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/8cbaeecec20cb4219572aa8b1f716bee2a3c28fa))

## [0.6.1](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.6.0...v0.6.1) (2026-12-23)


### Bug Fixes

* **upgrade:** give a kernel one start again after a failed try ([#17](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/17)) ([9cf3268](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/9cf3268284772b6dc07f3ed9cb31e5a3bd1474eb))

## [0.6.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.5.0...v0.6.0) (2026-12-23)


### Features

* **upgrade:** restart by itself when a new kernel crashes ([#15](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/15)) ([0cab2af](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/0cab2af9d5276e1871134aa6c8a826ad998e8503))

## [0.5.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.4.0...v0.5.0) (2026-12-23)


### Features

* **upgrade:** give a new kernel one start with the old one as the way back ([#13](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/13)) ([73ef46f](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/73ef46fb89e6c4bf6f64369d778afebe2280b67b))

## [0.4.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.3.1...v0.4.0) (2026-12-23)


### Features

* **upgrade:** shut HA guests down before the restart ([#9](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/9)) ([290b2f2](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/290b2f25322c39f7bb11fb425820eacc5cf88c0d))
* **upgrade:** start the guests that ran before the upgrade ([#11](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/11)) ([bdb1ea0](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/bdb1ea0d13fcf42f82b9d8dbf75767b63474e957))


### Bug Fixes

* **upgrade:** install the kernel headers before the new kernel ([#10](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/10)) ([3569c2c](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/3569c2cf6bc8dc2d892a2abecbf293fb4ecf75d4))

## [0.3.1](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.3.0...v0.3.1) (2026-12-23)


### Bug Fixes

* **upgrade:** count a guest backup only for the disks it contains ([#7](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/7)) ([02aa652](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/02aa6520492dc3aebf4d2e7027d585e3257393c9))

## [0.3.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.2.0...v0.3.0) (2026-12-23)


### Features

* **upgrade:** check the copies of datasets outside the guest disks ([#5](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/5)) ([ba29660](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/ba296608bb058464eb2b17e7da90edd209b1a47f))

## [0.2.0](https://github.com/jpe-ansible/ansible-collection-proxmox/compare/v0.1.0...v0.2.0) (2026-12-23)


### Features

* **upgrade:** add a metrics gate and an age limit per copy target ([#3](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/3)) ([f9ff218](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/f9ff218dce585ebb066841ccfea06f8e659e13c2))

## 0.1.0 (2026-12-22)


### Features

* **collection:** add the node configuration and upgrade roles ([#1](https://github.com/jpe-ansible/ansible-collection-proxmox/issues/1)) ([8a73de5](https://github.com/jpe-ansible/ansible-collection-proxmox/commit/8a73de50f8a867313c92f67779fdac02e132f762))

## Changelog

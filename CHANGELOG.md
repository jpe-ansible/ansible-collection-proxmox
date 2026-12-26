# Changelog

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

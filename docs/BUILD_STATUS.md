# KT6 OpenWrt 24.10 bring-up status

## Baseline

- OpenWrt source ref: `v24.10.0`
- Target/subtarget: `ramips/mt7621`
- Board: `vikoomlink,kt6`
- SoC: MediaTek MT7621
- Wireless: dual-radio MT7915 family
- Build host: GitHub Actions (no local build requirement)

## Completed in bootstrap

- [x] Create isolated working branch `work/kt6-openwrt-24.10-bootstrap`.
- [x] Preserve the captured live DTB and record its SHA-256.
- [x] Add hardware evidence and uncertainty manifest.
- [x] Add a GitHub Actions job to validate/decompile the live DTB.
- [x] Explicitly keep firmware build and flashing disabled.

## Engineering gates before a firmware build

### Gate A — Device tree and flash layout

- [ ] Review the decoded live DTS from the workflow artifact.
- [ ] Resolve all NAND partitions and nested firmware/kernel/UBI relationships.
- [ ] Determine NAND page/OOB/erase geometry and bad-block management.
- [ ] Confirm bootloader boot source, slot selection, kernel format, and load address.
- [ ] Confirm Ethernet switch/PHY topology and GPIO/LED/key wiring.

### Gate B — Factory data and MT7915

- [ ] Map the factory partition without publishing or committing raw calibration data.
- [ ] Identify EEPROM and precalibration offsets for each MT7915 PCIe function.
- [ ] Confirm whether the 3,584-byte EEPROM observation applies to both PHYs.
- [ ] Implement NVMEM/caldata handling using the 24.10 kernel's supported path.
- [ ] Verify MAC address derivation and ensure unique addresses are preserved.

### Gate C — Image and upgrade path

- [ ] Determine the exact vendor kernel wrapper and image acceptance rules.
- [ ] Design the 24.10 device image recipe from verified geometry, not a similar board.
- [ ] Review the sysupgrade platform handler and compatibility checks.
- [ ] Ensure image size and UBI volume layout fit the actual device.
- [ ] Define a recovery procedure before any device-side installation.

### Gate D — Build and static validation

- [ ] Add the KT6 DTS and `mt7621.mk` device definition to a pinned OpenWrt source tree.
- [ ] Build the kernel and image on GitHub Actions.
- [ ] Run image metadata, partition, size, and package checks.
- [ ] Produce an initramfs/recovery test image if the boot chain supports it.
- [ ] Review build logs and artifacts before considering field testing.

## Safety policy

A successful compilation does not establish that an image is bootable or safe
to install. No sysupgrade/factory image may be presented as installable until
all gates above are reviewed. Never force image validation and never write
bootloader, factory, or raw NAND partitions as a diagnostic shortcut.

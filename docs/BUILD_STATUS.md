# KT6 OpenWrt 24.10 bring-up status

## Baseline

- OpenWrt source ref: `v24.10.0`
- Target/subtarget: `ramips/mt7621`
- Board: `vikoomlink,kt6`
- SoC: MediaTek MT7621
- Wireless: dual-radio MT7915 family
- Build host: GitHub Actions (no local build requirement)

## Completed

- [x] Isolated working branch `work/kt6-openwrt-24.10-bootstrap`.
- [x] Preserved the live DTB and recorded its SHA-256.
- [x] Captured MTD offsets/sizes and NAND page/erase/OOB geometry.
- [x] Captured UBI volume sizes and current bad-block count.
- [x] Added hardware evidence and an explicit uncertainty manifest.
- [x] Added the first DTB audit workflow.
- [ ] First CI run exposed a false-negative in the audit script's DTS text matching; the check is being corrected to read root properties directly with `fdtget`.

## Engineering gates before firmware image generation

### Gate A — Device tree and flash layout

- [ ] Pass DTB audit and review the decoded live DTS.
- [ ] Resolve NAND ECC and bad-block remapping (NMBM/BMT) behavior.
- [ ] Confirm bootloader boot source, slot selection, kernel format, load/entry expectations.
- [ ] Confirm Ethernet switch/PHY topology and GPIO/LED/key wiring.

### Gate B — Factory data and MT7915

- [ ] Map factory partition structure without publishing raw calibration data.
- [ ] Identify EEPROM and precalibration offsets for each MT7915 PCIe function.
- [ ] Confirm whether 3,584-byte EEPROM observation applies to both PHYs and how each is obtained.
- [ ] Implement and test the 24.10 NVMEM/caldata path.
- [ ] Verify MAC address derivation and preserve unique addresses.

### Gate C — Image and upgrade path

- [ ] Determine vendor kernel wrapper and image acceptance rules.
- [ ] Design image recipe from verified geometry, not a similar board.
- [ ] Review sysupgrade platform handler and compatibility checks.
- [ ] Ensure image size and UBI layout fit the actual device.
- [ ] Define recovery procedure before any device-side installation.

### Gate D — Build and static validation

- [ ] Add KT6 DTS and `mt7621.mk` device definition to pinned OpenWrt source.
- [ ] Build kernel and image on GitHub Actions.
- [ ] Run image metadata, partition, size, and package checks.
- [ ] Produce an initramfs/recovery test image only if boot chain supports it.
- [ ] Review logs and artifacts before field testing.

## Safety policy

A successful compilation does not establish that an image is bootable or safe
to install. No sysupgrade/factory image may be presented as installable until
all gates above are reviewed. Never force image validation and never write
bootloader, factory, or raw NAND partitions as a diagnostic shortcut.

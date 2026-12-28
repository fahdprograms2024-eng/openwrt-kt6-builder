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
- [x] Resolved live DTB MT7915 `mediatek,mtd-eeprom` phandle to the
      `factory` partition at offset zero for the observed `wifi@0,0` node.
- [x] Resolved factory `macaddr` NVMEM cell at offset `0x8004`, length 6.
- [x] Captured runtime ECC strength (4 bits), step size (512 bytes), and
      bitflip threshold (3) from MTD sysfs.
- [x] Confirmed `kernel` and `ubi` are nested fixed partitions under
      `firmware`, including their exact relative and absolute offsets.
- [x] Recorded evidence in hardware manifest and README.
- [x] Added pinned OpenWrt 24.10 source review.
- [x] Hardware DTB audit passed on evidence commit
      `24443efb959e6d6c171487b61df96241fba8f7f8` (Actions run
      `52214887414`).

## Engineering gates before firmware image generation

### Gate A — Device tree and flash layout

- [x] Pass DTB audit for the captured live DTB.
- [x] Record nested `kernel` and `ubi` child `reg` properties.
- [ ] Resolve NAND ECC mode and bad-block remapping (NMBM/BMT) behavior.
- [ ] Confirm bootloader boot source, slot selection, kernel format, load/entry expectations.
- [ ] Confirm Ethernet switch/PHY topology and GPIO/LED/key wiring.

### Gate B — Factory data and MT7915

- [ ] Map factory partition structure without publishing raw calibration data.
- [x] Resolve the live DTB EEPROM phandle and its factory offset for `wifi@0,0`.
- [ ] Reconcile the observed EEPROM property with both MT7915 PHYs
      and implement/test the OpenWrt 24.10 calibration path.
- [ ] Confirm whether the 3,584-byte EEPROM observation applies to both PHYs
      and how each is obtained.
- [ ] Verify MAC address derivation and preserve unique addresses.

### Gate C — Image and upgrade path

- [ ] Determine vendor kernel wrapper and image acceptance rules.
- [ ] Design image recipe from verified geometry, not a similar board.
- [ ] Review sysupgrade platform handler and compatibility checks.
- [ ] Ensure image size and UBI layout fit the actual device.
- [ ] Define recovery procedure before any device-side installation.

### Gate D — Build and static validation

- [ ] Add KT6 DTS and `mt7621.mk` device definition to pinned OpenWrt source.
- [ ] Build kernel and image on GitHub Actions only after the preceding
      hardware and boot-chain gates are sufficiently resolved.
- [ ] Run image metadata, partition, size, and package checks.
- [ ] Produce an initramfs/recovery test image only if boot chain supports it.
- [ ] Review logs and artifacts before field testing.

## Safety policy

A successful compilation does not establish that an image is bootable or safe
to install. No sysupgrade/factory image may be presented as installable until
all gates above are reviewed. Never force image validation and never write
bootloader, factory, or raw NAND partitions as a diagnostic shortcut.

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
- [x] Resolved Ethernet `mac@0` and `mac@1` NVMEM phandle `0x12` to
      that same `factory/macaddr@8004` cell; final per-interface MAC derivation
      remains unverified.
- [x] Captured runtime ECC strength (4 bits), step size (512 bytes), and
      bitflip threshold (3) from MTD sysfs.
- [x] Confirmed `kernel` and `ubi` are nested fixed partitions under
      `firmware`, including their exact relative and absolute offsets.
- [x] Recorded evidence in hardware manifest and README.
- [x] Added pinned OpenWrt 24.10 source review.
- [x] Hardware DTB audit passed on commit
      `2df5173f4a17f812263ecb98b3672659a33051d6` (latest verified Actions
      run `52215060764`, conclusion: success).

## Engineering gates before firmware image generation

### Gate A — Device tree and flash layout

- [x] Pass DTB audit for the captured live DTB.
- [x] Record nested `kernel` and `ubi` child `reg` properties.
- [x] Record runtime ECC strength/step/threshold from MTD sysfs.
- [ ] Resolve NAND ECC mode and bad-block remapping (NMBM/BMT) behavior;
      live DTB inspection did not expose NMBM/BMT properties, which is not
      sufficient to rule out bootloader/vendor remapping.
- [ ] Confirm bootloader boot source, slot selection, kernel format,
      load/entry expectations. Read-only evidence so far: `bootcmd=mtkautoboot`,
      `bootdelay=0`, and FDT magic at offset zero of MTD4; image format
      remains unclassified.
- [ ] Confirm Ethernet switch/PHY topology and GPIO/LED/key wiring.

### Gate B — Factory data and MT7915

- [ ] Map factory partition structure without publishing raw calibration data.
- [x] Resolve the live DTB EEPROM phandle and its factory offset for `wifi@0,0`.
- [ ] Reconcile the observed EEPROM property with both MT7915 PHYs
      and implement/test the OpenWrt 24.10 calibration path.
- [ ] Confirm whether the 3,584-byte EEPROM observation applies to both PHYs
      and how each is obtained.
- [ ] Verify per-interface MAC address derivation and preserve unique addresses.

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


## Latest read-only boot-chain evidence

- `/etc/fw_env.config`: `/dev/mtd1 0x0 0x20000 0x20000`.
- `fw_printenv`: `bootcmd=mtkautoboot`, `bootdelay=0`.
- MTD4 begins with FDT magic (`d0 0d fe ed`); only the first 64 bytes
  were inspected. This is not enough to identify the complete image format.
- No `mediatek,nmbm` or `mediatek,bmt` property was found in the inspected
  live NAND node. Bad-block remapping remains unresolved.
- OpenWrt 24.10 I-O DATA WN-DEAX1800GR source uses NMBM and BMT ranges, but
  those settings are explicitly board-specific and are not transferable to KT6.

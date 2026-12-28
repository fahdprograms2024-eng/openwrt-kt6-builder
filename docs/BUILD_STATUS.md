# KT6 OpenWrt 24.10 bring-up status

## Baseline

- OpenWrt source ref: `v24.10.8`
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
- [x] Resolved Ethernet `mac@0` and `mac@1` to the shared
      `factory/macaddr@8004` base cell and decoded GMAC1's vendor increment
      value `0xfffffffd` (-3).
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
- [x] Identify the current MTD4 container as FIT from its FDT header,
      description string, and `images/kernel-1` node (Linux 5.15.137).
- [x] Decode the current FIT default configuration, kernel/FDT metadata,
      load/entry values, and per-image hash algorithms from read-only MTD
      hexdumps. Vendor bootloader acceptance, signature enforcement, and
      boot region/slot behavior remain unresolved.
- [x] Confirm Ethernet switch/PHY topology and GPIO/LED/key wiring from the live DTB.

### Gate B — Factory data and MT7915

- [ ] Map factory partition structure without publishing raw calibration data.
- [x] Resolve the live DTB EEPROM phandle and its factory offset for `wifi@0,0`.
- [ ] Reconcile the observed EEPROM property with both MT7915 PHYs
      and implement/test the OpenWrt 24.10 calibration path.
- [ ] Confirm whether the 3,584-byte EEPROM observation applies to both PHYs
      and how each is obtained.
- [x] Decode the live GMAC derivation metadata: `mac@1` uses the shared factory base cell with `mac-address-increment = <0xfffffffd>` (-3); `mac@0` uses the base address. OpenWrt 24.10 implementation will use the `mac-base` fixed-layout NVMEM mechanism, followed by build-time/runtime validation.

### Gate C — Image and upgrade path

- [x] Identify the existing MTD4 kernel container as FIT.
- [x] Decode FIT default configuration, kernel/FDT payload metadata,
      load/entry values, and per-image hash algorithms. Signature enforcement
      and vendor bootloader acceptance remain unresolved.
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
- MTD4 begins with FIT/FDT magic (`d0 0d fe ed`); subsequent structural
  inspection confirmed a FIT container. See the decoded metadata below.
- No `mediatek,nmbm` or `mediatek,bmt` property was found in the inspected
  live NAND node. Bad-block remapping remains unresolved.
- OpenWrt 24.10 I-O DATA WN-DEAX1800GR source uses NMBM and BMT ranges, but
  those settings are explicitly board-specific and are not transferable to KT6.


## OpenWrt 24.10 driver-source findings (pinned source review)

### MT7915 EEPROM and DBDC

- [x] Reviewed OpenWrt's pinned mt76 source
      `eb567bc7f9b692bbf1ddfe31dd740861c58ec85b` (the exact `PKG_SOURCE_VERSION` in OpenWrt v24.10.8).
- [x] Confirmed `MT7915_EEPROM_SIZE = 3584`, matching the observed
      debugfs file size.
- [x] Confirmed `mt76_eeprom_init()` reads the device node's
      `mediatek,mtd-eeprom` phandle and offset, resolves the referenced
      MTD partition, and reads the requested EEPROM length.
- [x] Confirmed the MT7915 DBDC secondary PHY is allocated as
      `MT_BAND1` under the same `mt7915_dev` and reads the shared
      `dev->mt76.eeprom.data` buffer. A second `wifi@` DT node or second
      EEPROM phandle is not required by this driver architecture.
- [x] Confirmed secondary PHY MAC selection uses `MT_EE_MAC_ADDR2`,
      with a local-address derivation fallback from the primary EEPROM MAC;
      `mt76_eeprom_override()` can override by a band child node with
      `reg = <1>` or by the parent node.
- [x] Confirmed optional flash pre-calibration uses the same
      `mediatek,mtd-eeprom` MTD reference at the EEPROM-defined
      `MT_EE_PRECAL` offset, then falls back to NVMEM cell `precal`.
- [x] Confirmed OpenWrt's `11-mt76-caldata` hotplug script has a special
      workaround only for `netis,n6`; KT6's direct MTD reference does not
      require that Netis-specific EEPROM rewrite.
- [ ] Determine whether the KT6 EEPROM flags request flash pre-cal data and
      whether the corresponding region is readable within the factory
      partition. This can be resolved from driver logs/runtime metadata
      without exporting raw calibration bytes.

### MT7621 NAND ECC and remapping

- [x] Confirmed the OpenWrt 24.10 MT7621 NAND driver uses host hardware ECC,
      512-byte sectors, and chooses ECC strength from the available OOB
      space. For the observed 2 KiB page / 64-byte OOB geometry, the
      calculated strength is 4 bits, matching runtime observations.
- [x] Confirmed no explicit ECC mode/strength DTS property is required by
      this driver path; do not hard-code one.
- [x] Confirmed the MT7621 NAND driver calls `mtk_bmt_attach()`, but the
      helper only activates Linux-side BMT/NMBM when the NAND DT node has
      `mediatek,bmt-v2`, `mediatek,nmbm`, or `mediatek,bbt`.
- [x] None of those activation properties were present in the captured KT6
      live NAND node. Do not add them or invent remap ranges.
- [ ] Determine whether the vendor bootloader independently performs NAND
      bad-block remapping; this is distinct from Linux BMT activation.

### Ethernet MAC mapping

- [x] Reviewed the Linux 6.6 MediaTek Ethernet driver path: each GMAC MAC
      child node is passed to `of_get_ethdev_address()`; this path does not
      automatically increment the NVMEM cell value.
- [x] Confirm both KT6 GMAC child nodes are enabled by DT semantics:
      `mac@0` has no status property (default `okay`), and `mac@1` is
      explicitly `okay`. Both reference the same NVMEM cell.
- [x] Resolve the per-port MAC mapping: GMAC0 uses the factory base cell at index 0; GMAC1 uses the same `mac-base` cell with index `0xfffffffd` (-3). The candidate DTS encodes this through the OpenWrt 24.10 fixed-layout NVMEM support; compilation/runtime validation remains pending.



## OpenWrt 24.10 NAND sysupgrade integration review

- [x] Reviewed
      `target/linux/ramips/mt7621/base-files/lib/upgrade/platform.sh`.
- [x] Confirmed `REQUIRE_IMAGE_METADATA=1` is set globally. Its
      `platform_check_image()` only has a special check for Buffalo devices
      and otherwise returns success; a KT6 port should add an explicit
      board-specific image check.
- [x] Confirmed `platform_do_upgrade()` explicitly routes listed NAND boards
      to `nand_do_upgrade`, while an unlisted board falls through to
      `default_do_upgrade`. KT6 is not currently listed. A KT6 integration
      must add an explicit `vikoomlink,kt6` case to the NAND path, but only
      after image and boot-chain compatibility are established.
- [x] Reviewed generic `nand.sh`: defaults are
      `CI_KERNPART=kernel`, `CI_UBIPART=ubi`, and
      `CI_ROOTPART=rootfs`. These names match the live KT6 child MTD
      partition labels and current UBI rootfs volume.
- [x] The common `Device/nand` macro uses 4 MiB kernel sizing, 128 KiB
      erase blocks and 2 KiB pages; these values match the observed KT6
      kernel partition and NAND geometry.
- [ ] Do not create the KT6 image recipe yet: current MTD4 is confirmed FIT,
      but acceptance of a newly generated FIT by the vendor bootloader,
      exact upgrade container behavior, and bad-block handling remain
      unverified.
- [ ] Add a KT6-specific `platform_check_image` and NAND upgrade case only
      after static image-format validation. Do not rely on the generic
      default upgrade path for an unlisted board.



## Follow-up read-only evidence: FIT and GMAC status

- `/dev/mtd4` begins with a valid FDT/FIT header. The 256-byte hexdump
  contains the description `MIPS OpenWrt FIT (Flattened Image Tree)`, an
  `images` node, a `kernel-1` image node, and the description
  `MIPS OpenWrt Linux-5.15.137`. Header `totalsize` is `0x002bb7b0`.
- `mac@0` has no `status` property (Device Tree default is `okay`);
  `mac@1` explicitly reports `okay`. Both are enabled and reference the
  same `factory/macaddr@8004` NVMEM cell. Treat duplicate MAC assignment as
  unresolved and do not copy the same cell mapping to both ports.
- FIT identification does not prove that the vendor bootloader accepts a
  newly built FIT. No device-side writes were performed.


## FIT metadata-name inspection

- [x] Confirmed FIT container and observed `kernel-1`, `fdt-1`, `hash-1`,
      `hash-2`, and `configurations` names through read-only inspection.
- [x] Confirmed property names `type`, `arch`, `compression`, `load`,
      `entry`, and `default` are present.
- [x] Decode actual property values and image data boundaries from
      read-only hexdumps; no additional tools were installed on the router.
- [x] Identify per-image `crc32` and `sha1` hash nodes. The digest values
      were observed but not independently recomputed against extracted data.
- [ ] Verify vendor bootloader FIT acceptance and whether signature
      enforcement is configured; hash nodes do not establish signature policy.


## Decoded current FIT metadata (read-only MTD4 inspection)

The following values were decoded from the FIT structure and payload boundaries
using read-only hexdumps of `/dev/mtd4`:

- FIT total size: `0x002bb7b0` (2,865,072 bytes).
- Default configuration: `config-1`.
- Configuration references: `kernel-1` and `fdt-1`.
- Kernel image:
  - FIT payload offset: `0x000000e4`.
  - Payload size: `0x002b8435`.
  - Type/architecture/OS: `kernel` / `mips` / `linux`.
  - Compression: `lzma`.
  - Load and entry: `0x82000000`.
  - Hash nodes: `crc32` and `sha1`.
- FDT image:
  - FIT payload offset: `0x002b865c`.
  - FDT totalsize: `0x00002c0d` (11,277 bytes).
  - Type/architecture/compression: `flat_dt` / `mips` / `none`.
  - Embedded FDT compatible includes `vikoomlink,kt6` and `mediatek,mt7621-soc`.
  - Hash nodes: `crc32` and `sha1`.

The FIT metadata inspected contains no identified signature node. This is not
proof that the bootloader does not enforce a signature or other vendor policy.
The existing image establishes the format currently stored in MTD4, but does
not prove that the bootloader accepts a newly generated FIT or that the legacy
upgrade path is safe across versions. No hash was independently recomputed
from extracted payload bytes. No device writes were performed.


## Latest decoded FIT and live-DTB follow-up (2026-12-28)

### FIT values now decoded from read-only MTD4 hexdumps

- FIT totalsize: `0x002bb7b0` (2,865,072 bytes).
- Default configuration: `config-1`; it references `kernel-1` and `fdt-1`.
- Kernel payload: offset `0x000000e4`, size `0x002b8435`, type `kernel`,
  arch `mips`, OS `linux`, compression `lzma`, load `0x82000000`,
  entry `0x82000000`; hash nodes `crc32` and `sha1`.
- FDT payload: offset `0x002b865c`, embedded FDT totalsize
  `0x00002c0d` (11,277 bytes), type `flat_dt`, arch `mips`,
  compression `none`; compatible includes `vikoomlink,kt6` and
  `mediatek,mt7621-soc`; hash nodes `crc32` and `sha1`.
- No signature node was identified in the inspected FIT metadata. This does
  not prove the vendor bootloader has no signature enforcement.
- Hash digest bytes were observed but not independently recomputed.

### Live DTB details from successful GitHub Actions artifact

- The latest hardware-audit run on branch HEAD
  `7cf9f59778107eb4a651c9f1379e3aa7778f0a08` completed successfully
  (push run `52218398339`, pull-request run `52218403730`).
- GMAC0 (`mac@0`) is an RGMII fixed-link 1 Gbit/s connection to switch
  CPU port 6. Switch ports 1, 2, and 3 are enabled and labelled LAN3, LAN2,
  and LAN1 respectively; ports 0 and 4 are disabled.
- GMAC1 (`mac@1`) is the WAN interface connected to PHY address 4.
- Both GMAC nodes reference factory cell `macaddr@8004`, but the live DTB
  explicitly carries `mac-address-increment = <0xfffffffd>` (-3) on
  `mac@1`. This is the vendor's address-derivation clue; it must not be
  treated as two intentionally identical MAC addresses.
- OpenWrt v24.10.0 includes
  `target/linux/generic/pending-6.6/804-nvmem-core-support-mac-base-fixed-layout-cells.patch`.
  Its `mac-base` NVMEM layout uses `eth_addr_add()` with a signed index.
  The legacy generic `mac-address-increment` patch was not present in the
  v24.10.0 source tree; recheck this against v24.10.8 before integration. Proposed DTS mapping: base cell index 0 for GMAC0
  and index -3 for GMAC1, subject to build validation.
- The live DTS also confirms PCIe reset GPIO, Reset/WPS keys, and blue/green/red
  status LEDs. No LED/key remapping is needed unless source-tree bindings
  differ during DTS integration.

### Current blocking gates

- Vendor bootloader acceptance of a newly generated FIT, signature policy,
  boot source/slot selection, and upgrade container behavior.
- NAND bad-block remapping behavior, including any bootloader-side scheme.
- MT7915 flash pre-calibration flags/region, without reading or exporting
  raw factory/calibration data.
- Full DTS integration and static build validation against OpenWrt v24.10.8.
- Safe NAND sysupgrade/recovery design. No firmware build or device write has
  been performed by the hardware-audit workflow.


## KT6 DTS candidate added (2026-12-28)

- Added candidate source:
  `openwrt-overlay/target/linux/ramips/dts/mt7621_vikoomlink_kt6.dts`.
- It is based on the decoded live DTB and the OpenWrt 24.10 `mt7621.dtsi`
  labels; validation is now pinned to release v24.10.8. It describes the three enabled LAN switch ports,
  switch CPU port 6, external WAN PHY at MDIO address 4, PCIe1 MT7915
  EEPROM reference, factory partition, nested kernel/UBI partitions,
  reset/WPS keys, and three active-low status LEDs.
- GMAC0 uses the factory `mac-base` NVMEM cell at index 0. GMAC1 uses
  the same base cell with argument `0xfffffffd` (-3), matching the
  live vendor DTB's `mac-address-increment` value. No MAC bytes were read.
- No NMBM/BMT declarations are added. No image recipe or sysupgrade handler
  has been added. This DTS is a candidate, not an installable firmware port.
- Added workflow `.github/workflows/kt6-dts-validation.yml` to compile the
  candidate against pinned OpenWrt v24.10.8 kernel headers and upload the
  compiled DTB. Its first run must be reviewed for actual success before
  marking DTS validation complete.

### Remaining blockers before image generation

1. Verify vendor bootloader acceptance and exact FIT/update container behavior.
2. Determine bootloader-side NAND bad-block remapping without writing flash.
3. Determine whether MT7915 EEPROM flags request flash pre-calibration; do not
   export or read raw factory/calibration data.
4. Review 24.10 NAND partition discovery and sysupgrade semantics against the
   nested live partition tree.
5. Compile and inspect the candidate DTB, then add the board network defaults
   and only later design a guarded image recipe.
6. OpenWrt 24.10 is end-of-life; treat this requested 24.10.8 baseline as
   a compatibility/bring-up target only, not a security-maintained release.
   Rebase to a maintained stable series before any field-ready image.


## Baseline update and DTS workflow correction (2026-12-28)

- The requested source baseline is now the latest published 24.10 point
  release, OpenWrt `v24.10.8`, replacing `v24.10.0` in the DTS workflow.
- The previous DTS validation run against v24.10.0 failed before preprocessing:
  the workflow had not selected the `ramips/mt7621` target, so the expected
  kernel build directory was not created. This was a workflow configuration
  failure; it did not establish whether the candidate DTS compiles.
- The workflow now seeds `.config` with `CONFIG_TARGET_ramips=y` and
  `CONFIG_TARGET_ramips_mt7621=y` before `make defconfig` and
  `make target/linux/prepare`.
- The next successful run must still prove DTS preprocessing, DTC compilation,
  and DTB property assertions. No kernel image, firmware image, sysupgrade
  package, or device write is part of this workflow.
- OpenWrt 24.10 reached end of security support in September 2026. Version
  24.10.8 is selected because it is the latest release in the requested
  series, not because it remains security-supported.


## Candidate DTS compile and artifact inspection (2026-12-28)

- GitHub Actions run `52219517935` completed with conclusion `success`
  against OpenWrt `v24.10.8` at source commit
  `b56e0e5cec0d88c563232a190665378415ea2b14`.
- All workflow steps succeeded: target configuration, ramips kernel source
  preparation, C preprocessor, DTC compilation, and artifact upload.
- Artifact `kt6-dts-candidate` (12,348-byte DTB; SHA-256
  `7f7a5212c1f60ede61906a8caf4e12228d13171300a63b465455bc3cf9ae88f1`)
  was downloaded and structurally inspected.
- Confirmed in the generated DTB: KT6 root compatible/model; u-boot,
  u-boot-env, factory, firmware and nested kernel/UBI partition ranges;
  factory fixed-layout NVMEM cell at relative offset `0x8004`, length 6;
  GMAC0 NVMEM index 0 and GMAC1 index -3; WAN PHY reference to MDIO
  address 4; switch CPU port 6 connected to GMAC0; LAN labels; MT7915
  EEPROM reference to factory offset 0; reset/WPS GPIOs; blue/green/red
  LED GPIOs. No NMBM/BMT activation properties were introduced.
- Confirmed directly in the v24.10.8 source that the
  `mac-base` fixed-layout NVMEM patch is present. Its post-processing uses
  `eth_addr_add()` with a signed index, matching the candidate's -3
  GMAC1 offset representation.
- The expanded workflow pass (`52220325329`) completed successfully with
  explicit `fdtget` assertions for the hardware mappings. A follow-up run
  (`52223719956`) also passed the `bootargs` and
  `bootargs-override` assertions.
- Boot-argument follow-up: OpenWrt v24.10.8 contains
  `target/linux/ramips/patches-6.6/314-MIPS-add-bootargs-override-property.patch`.
  On MIPS this makes `chosen.bootargs-override` replace the bootloader or
  DT-provided command line. The live vendor DTB contains
  `bootargs = "console=ttyS0,115200 firmware1"` plus
  `bootargs-override = "console=ttyS0,115200"`, and the observed runtime
  `/proc/cmdline` is exactly the override value. This resolves the Linux
  kernel command-line behavior: `firmware1` is not passed to Linux when
  this override is active. The candidate now mirrors both chosen properties
  and the workflow asserts them and verifies the pinned kernel patch exists.
  This does NOT establish whether the bootloader uses `firmware1` internally
  for slot selection before starting Linux; slot selection, FIT acceptance,
  and update-container behavior remain unresolved.
- This workflow compiles only the candidate DTB. It does not build the
  OpenWrt kernel, a firmware image, an initramfs, or sysupgrade package.
  No device-side changes have been made.


## Bootargs override analysis and validation (2026-12-28)

- Reviewed the exact OpenWrt v24.10.8 patch
  `target/linux/ramips/patches-6.6/314-MIPS-add-bootargs-override-property.patch`.
  Its MIPS early command-line code replaces the bootloader/DT command line
  with `/chosen/bootargs-override` when that property is present.
- The live KT6 vendor DTB has
  `bootargs = "console=ttyS0,115200 firmware1"` and
  `bootargs-override = "console=ttyS0,115200"`. The captured runtime
  `/proc/cmdline` contains only `console=ttyS0,115200`, consistent with
  the override taking effect.
- Updated the candidate DTS to carry the same explicit
  `bootargs-override = "console=ttyS0,115200"` while retaining the
  console-only `bootargs`.
- Extended CI to assert both chosen properties and check that the pinned
  v24.10.8 ramips kernel patch is present. This confirms Linux command-line
  override behavior, not U-Boot's pre-kernel slot selection or NAND update
  behavior. The `firmware1` token must not be interpreted as proof of an
  A/B slot scheme.
- The expanded DTS workflow run `52220325329` completed successfully.
  Artifact `kt6-dts-candidate` (12,348-byte DTB) was downloaded; ZIP
  SHA-256 matches GitHub's artifact digest:
  `53cdafd1a05ff554441157d26de37a3385dfc0da53a6e42ee832b0801c3f30eb`.
  The workflow's DTC and fdtget assertions passed. This remains DTS-only
  validation, not a kernel or firmware image build.


## Exact OpenWrt 24.10.8 MT7915 source and calibration path (2026-12-28)

- Corrected the source pin used for driver review: the actual
  `package/kernel/mt76/Makefile` in OpenWrt `v24.10.8` pins mt76 to
  `eb567bc7f9b692bbf1ddfe31dd740861c58ec85b`. An earlier reviewed mt76
  revision (`8e4f72b682e9070108536507c5e2720b18c3816d`) is not the exact
  package revision shipped by this OpenWrt tag.
- In that exact mt76 revision, MT7915 EEPROM loading resolves the
  `mediatek,mtd-eeprom` phandle to an MTD partition and adds the supplied
  offset before calling `mtd_read()`. With the candidate's
  `<&factory 0>`, EEPROM offset zero and subsequent pre-cal offsets are
  relative to the start of the `factory` partition.
- The driver attempts flash pre-cal only when it loaded EEPROM in flash mode
  and the EEPROM pre-cal flag at `0x62` is nonzero. For MT7915, the
  pre-cal data starts at relative offset `0xe10`. The source-defined
  group-calibration plus DPD length is 105,488 bytes (`0x19c10`), ending
  at `0x1aa20`; this range fits inside the observed `0x80000` factory
  partition.
- The driver reads that pre-cal range from the referenced MTD partition
  first, then falls back to an NVMEM cell named `precal`. If both reads
  fail, it logs a warning; the current init path does not treat the
  pre-cal helper's return value as a fatal EEPROM initialization error.
- This proves the candidate's factory-partition reference can address the
  driver's expected pre-cal region without adding a second Wi-Fi node or
  exposing raw calibration data. It does NOT prove that this particular
  unit's flag is set or that its calibration bytes are present and valid.
  Those two facts remain a runtime/metadata check; do not export or dump
  EEPROM/factory contents.
- Added a CI source-audit step that derives the mt76 commit from the pinned
  OpenWrt package Makefile, checks out that exact revision, and verifies the
  EEPROM/pre-cal offsets, conditional logic, MTD-relative addressing, and
  that the calculated pre-cal window fits the known factory partition.
- Run `52223719956` passed the DTS and bootargs checks before this additional
  MT7915 source-audit step was added. The new step is pending its own CI
  result; do not claim it has passed until the next workflow run completes.
- Latest downloaded artifact from run `52223719956`:
  `kt6-dts-candidate`, 12,402-byte DTB. ZIP SHA-256
  `fd67a42c9278527063e801c3582532ae9bcb2f9502f07401c1d2a950a22864d3`;
  DTB SHA-256
  `baac5d9ca523484fc20609fcfb9073f3e086e2a8e14018ada64e890c51650ff3`.
  GitHub's artifact digest matched the downloaded ZIP hash.


## MT7915 source-audit CI correction history (2026-12-28)

- Workflow run `52230544882` failed in the new source-audit step because
  the initial check looked for `MT7915_EEPROM_SIZE` in `eeprom.h`;
  the exact v24.10.8 mt76 source defines it in `mt7915/mt7915.h`.
  The check was corrected to read the actual driver header.
- Workflow run `52230566714` then failed because the Python raw-regex
  patterns in the workflow contained doubled backslashes. The patterns
  were corrected to use normal regex whitespace escapes.
- The corrected workflow at `c4e200dddfe927db7a8fc3132e919f29ffc98536`
  was subsequently superseded by the final regex correction in commit
  `1fc04b4ca597e6af50a537410812cac9450800f0`.
- The first corrected-source run `52230759121` still failed because the
  calibration-size regex expressions needed another correction. This was
  a validation-script defect, not evidence of a driver or hardware mismatch.
- The final run `52372444265` completed successfully. The exact pinned mt76
  checkout, MT7915 EEPROM/pre-cal source assertions, ramips kernel preparation,
  DTS preprocessing, DTC compilation, and all DTB property assertions passed.
- Artifact `kt6-dts-candidate` was downloaded and checked locally:
  ZIP size 3,332 bytes; GitHub artifact digest and downloaded ZIP SHA-256
  both equal `3138d277bcc552c1e5069b661bd0dd0e8a2ad7c1bce92b305a5540143d6d6a00`.
  The contained DTB is 12,402 bytes, Device Tree Blob v17, SHA-256
  `baac5d9ca523484fc20609fcfb9073f3e086e2a8e14018ada64e890c51650ff3`.
  This validates the candidate DTB and the source-audit assertions only;
  it is not a kernel, initramfs, firmware, or sysupgrade build.


## Final MT7915 source-audit and DTS CI pass (2026-12-28)

- Final workflow run: `52372444265`, commit
  `1fc04b4ca597e6af50a537410812cac9450800f0`, conclusion: success.
- The exact OpenWrt v24.10.8 mt76 revision
  `eb567bc7f9b692bbf1ddfe31dd740861c58ec85b` was checked out and the
  MT7915 EEPROM/pre-cal source assertions passed, including EEPROM size,
  pre-cal flag and offset, group/DPD calibration lengths, flash-mode/flag
  condition, MTD-first read, NVMEM fallback, and factory partition bounds.
- The pinned ramips kernel source preparation, DTS preprocessing, DTC
  compilation, and candidate DTB assertions all passed.
- Artifact `kt6-dts-candidate` (ZIP 3,332 bytes) was downloaded.
  GitHub's artifact digest matches the downloaded ZIP SHA-256:
  `3138d277bcc552c1e5069b661bd0dd0e8a2ad7c1bce92b305a5540143d6d6a00`.
  It contains `mt7621_vikoomlink_kt6.dtb` (12,402 bytes, FDT v17),
  SHA-256 `baac5d9ca523484fc20609fcfb9073f3e086e2a8e14018ada64e890c51650ff3`.
- This is a successful DTS compile and static source audit. It does not
  establish the actual unit's EEPROM pre-cal flag/data, vendor U-Boot FIT
  acceptance, NAND remapping behavior, or safe update-container semantics.
- No kernel, initramfs, firmware image, or sysupgrade package was built.
  No device-side operation or flash write was performed.


## External MediaTek MT7621 bootloader references — not KT6 evidence (2026-12-28)

- A public OpenWrt issue for the unrelated ELECOM WRC-X1800GS (also MT7621)
  records a MediaTek SDK-style U-Boot environment with
  `bootcmd=mtkautoboot`, a startup menu invoking `mtkboardboot`, and
  boot diagnostics checking an FW1 combo magic/checksum before loading a FIT.
  This is a useful lead for identifying the family of vendor boot flow, but
  it is not proof that KT6 uses the same U-Boot build, slot metadata, image
  validation, or update format:
  https://github.com/openwrt/openwrt/issues/22270
- OpenWrt's unrelated TP-Link EX220-v1 NAND DTS documents a vendor U-Boot
  using NMBM and a firmware1 region containing a FIT kernel followed by UBI.
  That board has explicit NMBM/remap declarations and a different flash
  layout. It must not be used to infer NMBM, remap ranges, or slot semantics
  for KT6:
  https://git.openwrt.org/openwrt/openwrt/tree/target/linux/ramips/dts/mt7621_tplink_ex220-v1-nand.dts
- The KT6 evidence remains limited to its own captured facts:
  `bootcmd=mtkautoboot`, `bootdelay=0`, the live FIT stored in the
  nested `kernel` partition, and the Linux-only `bootargs-override`
  behavior. No U-Boot console session, environment mutation, bootloader
  binary analysis, or flash write has been performed.
- Therefore the bootloader acceptance/signature policy, any FW1/FW2 or
  combo metadata, NAND remapping, and exact update container remain blocked.
  Do not try another board's `mtkupgrade`, `mtkboardboot`, NMBM, or
  sysupgrade recipe on KT6 without KT6-specific evidence.

## MT7621 MediaTek SDK U-Boot source comparison (2026-12-29)

- Located public MT7621-specific MediaTek SDK U-Boot source:
  `DragonBluep/uboot-mt7621`, revision
  `636b6e7c0db8a7bf0c5becfbc0e3660be6736ba3`.
  This is a source-family reference, not evidence that KT6 contains this
  exact U-Boot build.
- Its NAND implementation of `mtkboardboot` is in
  `board/ralink/mt7621_nand_rfb/cmd_mtkboardboot.c`. It optionally calls
  `dual_image_check()` when `CONFIG_MTK_DUAL_IMAGE_SUPPORT` is enabled,
  then invokes `nboot firmware` and a second `nboot` using
  `CONFIG_DEFAULT_NAND_KERNEL_OFFSET`. When
  `CONFIG_ENABLE_NAND_NMBM` is enabled, it uses the `nmbm` command path
  instead. The separate NOR implementation has different logic and must not
  be applied to this NAND device.
- The reference NAND defconfigs set
  `CONFIG_DEFAULT_NAND_KERNEL_OFFSET=0x180000`. The non-NMBM reference
  defconfig describes 512 KiB U-Boot + 512 KiB environment + 512 KiB factory
  + remaining firmware, with `bootcmd=mtkautoboot`. This offset and
  partition arrangement align with KT6's observed firmware start and nested
  kernel start at absolute NAND offset `0x180000`. This is a strong
  compatibility clue, not proof of identical U-Boot configuration.
- The same source tree also contains a separate NMBM defconfig, which
  explicitly enables `CONFIG_ENABLE_NAND_NMBM` and changes the MTD device
  namespace to `nmbm0`. The existence of this alternate build confirms
  that NMBM use is a build-time choice in this reference tree; it does not
  tell us which choice KT6 uses. The absence of NMBM properties in the Linux
  live DTB does not settle bootloader-side remapping.
- No dual-image behavior should be inferred from the command name. In this
  source family, dual-image checking is conditional at compile time and
  requires separately configured main and backup partition names. KT6's
  captured MTD table has no `firmware2` partition, so a dual-image
  configuration from another board must not be copied.
- This comparison narrows the next evidence needed to a KT6-specific
  read-only UART boot log (U-Boot banner/version and NAND/NMBM initialization
  messages) or an identifiable bootloader build string. Until then, do not
  add NMBM/BMT properties, a second firmware slot, or an image/upgrade recipe.
- Source references:
  `https://github.com/DragonBluep/uboot-mt7621/blob/636b6e7c0db8a7bf0c5becfbc0e3660be6736ba3/board/ralink/mt7621_nand_rfb/cmd_mtkboardboot.c`
  `https://github.com/DragonBluep/uboot-mt7621/blob/636b6e7c0db8a7bf0c5becfbc0e3660be6736ba3/configs/mt7621_nand_ax_rfb_defconfig`
  `https://github.com/DragonBluep/uboot-mt7621/blob/636b6e7c0db8a7bf0c5becfbc0e3660be6736ba3/configs/mt7621_nmbm_ax_rfb_defconfig`

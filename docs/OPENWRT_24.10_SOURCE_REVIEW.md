# OpenWrt 24.10 source review for KT6

## Scope

Source reviewed against the immutable OpenWrt tag `v24.10.0`. This is a
source-level compatibility review, not a completed device port. The board
remains unsupported until a KT6 DTS, image recipe, upgrade path, and runtime
validation are implemented.

## Findings

### MT7621 NAND controller

Source file:
`target/linux/ramips/dts/mt7621.dtsi`

The SoC include declares the NAND controller as:

- compatible: `mediatek,mt7621-nfc`
- register windows: NFI at `0x1e003000`, ECC at `0x1e003800`
- clock: `MT7621_CLK_NAND`
- default status: `disabled`

A board DTS must enable the controller. The SoC include does not prescribe
the KT6-specific ECC mode, NAND partition layout, or bad-block remapping
policy. The KT6 live DTB reports runtime ECC strength/step via MTD sysfs, but
that does not identify the complete controller mode or vendor remapping.

### MT76 calibration in OpenWrt 24.10

Source file:
`target/linux/ramips/mt7621/base-files/etc/hotplug.d/firmware/11-mt76-caldata`

At tag `v24.10.0`, the MT7915 DBDC EEPROM firmware hotplug case contains a
board-specific extraction path for `netis,n6`. It reads the first 0xe00
bytes from `/dev/mtd2` and patches byte 0x190 to 0x92. There is no KT6 case
in this script.

This means the KT6 calibration path cannot be assumed to work merely because
the live DTB contains `mediatek,mtd-eeprom`. The exact behavior of the
pinned mt76 driver and the expected EEPROM firmware request must be verified
before choosing between a driver-supported MTD property, an NVMEM binding,
or a narrowly scoped board hotplug implementation. Do not copy the Netis N6
EEPROM patch or its offsets to KT6.

The OpenWrt 24.10 mt76 package pins source revision
`8e4f72b682e9070108536507c5e2720b18c3816d` and the MT7915 firmware package
installs `mt7915_wa.bin`, `mt7915_wm.bin`, and
`mt7915_rom_patch.bin`, matching the firmware filenames observed on KT6.

### MT7915 NVMEM reference

Reference source:
`target/linux/ramips/dts/mt7621_iodata_wn-deax1800gr.dts`

This board describes an MT7915 device using:

- NVMEM cell names `eeprom` and `precal`
- an EEPROM cell beginning at offset zero
- a separate precalibration cell

It is useful as a driver-binding reference only. Its NAND partitions, MAC
offsets, NMBM/BMT remap ranges, precalibration offsets, and image geometry are
specific to I-O DATA and must not be copied to KT6. The KT6 live DTB currently
shows `mediatek,mtd-eeprom = <0x18 0>` for the observed Wi-Fi node, not the
same NVMEM cell list. The second PHY's relationship to this single PCIe
device-level EEPROM source still needs driver-level confirmation.

### NAND image recipe reference

Source file:
`target/linux/ramips/image/mt7621.mk`

The `netis_n6` recipe uses the generic NAND image helper, a FIT/LZMA kernel,
a fixed kernel pad size, appended UBI, and Netis-specific metadata. Its
`IMAGE_SIZE`, kernel layout, metadata, and firmware acceptance are not KT6
evidence and must not be reused as-is.

The live KT6 geometry instead establishes a 4 MiB kernel child and a UBI
child occupying the remaining 118.5 MiB of the firmware partition. The
bootloader's accepted kernel container and the exact sysupgrade/factory
container remain unknown; therefore no image recipe is approved yet.

### Upgrade integration

Source file:
`target/linux/ramips/mt7621/base-files/lib/upgrade/platform.sh`

At tag `v24.10.0`, KT6 is not listed in the board-specific
`platform_do_upgrade()` cases. The existing `sim,simax1800t` case is an
example of a board routed to `nand_do_upgrade`, but this is not evidence
that KT6 can use the same upgrade flow. The legacy vendor KT6 handler calling
`nand_do_upgrade` is also insufficient to establish cross-version image
compatibility.

The 24.10 platform image check is permissive for most boards, so the presence
of a successful generic image check must not be treated as proof of KT6
compatibility. KT6 needs explicit, reviewed image validation and upgrade
handling after the boot format is identified.

### Network defaults

Source file:
`target/linux/ramips/mt7621/base-files/etc/board.d/02_network`

The existing board defaults include a LAN/WAN grouping with three LAN ports
and one WAN interface for several MT7621 boards. KT6's running
`/etc/board.json` reports LAN ports `lan1`, `lan2`, `lan3` and WAN
device `wan`; physical switch topology and exact port mapping still need
confirmation before adding the KT6 board case.

## Decisions

1. Do not copy another board's NAND partitions, NMBM/BMT declarations,
   calibration offsets, or image recipe.
2. Do not enable firmware image generation until bootloader format, NAND
   remapping, and the MT7915 calibration path have been verified.
3. The next device evidence should focus on bootloader image expectations and
   the actual NAND bad-block/remapping implementation. No write operation is
   required for that investigation.

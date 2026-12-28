# KT6 hardware evidence

## Captured live device tree

- Input: `kt6-live.dtb`
- Captured from: `/sys/firmware/fdt` on the running KT6
- Size: 12,288 bytes
- SHA-256: `f3801c566ec688775c340a9eae317dedc8df16f29088948bfee97d3e42df4831`
- Root compatible: `vikoomlink,kt6`, `mediatek,mt7621-soc`
- Model string: `Vikoomlink-Kt6`

The DTB is a live hardware description, not a firmware image. Keep the
original binary unchanged. Any DTS generated from it is an audit artifact and
must not be treated as a ready-to-ship upstream DTS without review.

## Confirmed running-system observations

- OpenWrt 23.05.2, kernel 5.15.137, target `ramips/mt7621`.
- SoC: MediaTek MT7621.
- Wi-Fi: two MT7915-family PHYs, one 2.4 GHz and one 5 GHz.
- Firmware files present: `mt7915_rom_patch.bin`, `mt7915_wa.bin`,
  `mt7915_wm.bin`.
- Reported EEPROM size: 3,584 bytes per PHY; the actual source and offsets
  are not yet established.

### MTD map

| MTD | Offset | Size |
|---|---:|---:|
| u-boot | 0x00000000 | 0x00080000 |
| u-boot-env | 0x00080000 | 0x00080000 |
| factory | 0x00100000 | 0x00080000 |
| firmware | 0x00180000 | 0x07a80000 |
| kernel (nested) | 0x00180000 | 0x00400000 |
| ubi (nested) | 0x00580000 | 0x07680000 |

The MTD sysfs geometry reports 131,072-byte erase blocks, 2,048-byte pages,
2,048-byte subpages, and 64-byte OOB. UBI reports 126,976-byte LEBs, 948
total LEBs, 20 reserved physical eraseblocks, and zero bad physical
eraseblocks at the time of capture. Its current volumes are `rootfs`
(35 LEBs) and `rootfs_data` (889 LEBs).

The kernel and UBI entries are nested partitions under `firmware`, not
independent top-level flash regions. These observations do not identify the
NAND ECC mode or the bootloader's bad-block remapping scheme.

## Important unresolved items

1. NAND controller ECC mode and whether the bootloader/kernel use NMBM, BMT,
   or another bad-block scheme.
2. Whether the bootloader expects a raw kernel, FIT, uImage, or proprietary
   wrapper; which region/slot it boots; and its load/entry expectations.
3. Exact factory partition byte layout and safe NVMEM cells. Raw factory and
   calibration contents must not be committed to this repository.
4. MT7915 EEPROM and precalibration source/offsets for each PCIe function.
5. Whether the old `nand_do_upgrade` path is compatible with a 24.10 image.
6. Whether the live DTB is passed unchanged by the bootloader or modified at
   runtime by vendor code.

The captured boot-log grep sections in the latest diagnostic bundle did not
return NAND/UBI or MT7915 initialization lines, so those log details remain
unverified. No firmware installation is authorized by the initial workflow.

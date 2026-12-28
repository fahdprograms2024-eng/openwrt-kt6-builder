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

## Device observations supplied from the running system

- SoC: MediaTek MT7621.
- Wi-Fi PCIe devices: MT7915 family, two radios (2.4 GHz and 5 GHz).
- NAND MTD table:
  - `u-boot`: offset `0x00000000`, size `0x00080000`
  - `u-boot-env`: offset `0x00080000`, size `0x00080000`
  - `factory`: offset `0x00100000`, size `0x00080000`
  - `firmware`: offset `0x00180000`, size `0x07a80000`
  - `kernel`: offset `0x00180000`, size `0x00400000`
  - `ubi`: offset `0x00580000`, size `0x07680000`
- UBI reports 948 LEBs, 126,976-byte LEB size, and volumes `rootfs` and
  `rootfs_data`.
- Firmware currently uses MT7915 files `mt7915_rom_patch.bin`,
  `mt7915_wa.bin`, and `mt7915_wm.bin`.

The MTD entries above are observations from `/proc/mtd`; the nested kernel/UBI
layout must be checked against the decoded live DTB and actual vendor image
format before being used in an OpenWrt image recipe.

## Important unresolved items

1. NAND chip capacity, page/OOB/erase geometry, ECC mode, and whether the
   bootloader uses NMBM, BMT, or another bad-block scheme.
2. Whether the vendor bootloader expects a raw kernel, FIT, uImage, or a
   proprietary wrapper; also which firmware slot/partition it boots.
3. The exact factory partition byte layout and safe NVMEM cells.
4. MT7915 EEPROM and precalibration source/offsets for both PCIe functions.
5. Whether the existing `nand_do_upgrade` path is compatible with the
   24.10 image layout. The presence of a handler in the old installation is
   not proof of cross-version compatibility.
6. Whether the live DTB is passed unchanged by the bootloader or has vendor
   modifications at runtime.

No firmware installation is authorized by this repository's initial workflow.

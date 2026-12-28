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
- MT7915 EEPROM: 3,584-byte shared device EEPROM buffer; OpenWrt 24.10
  DBDC source review confirms PHY1 shares the same buffer (not an independent
  EEPROM source).

### NAND MTD map

| MTD | Absolute offset | Size |
|---|---:|---:|
| u-boot | 0x00000000 | 0x00080000 |
| u-boot-env | 0x00080000 | 0x00080000 |
| factory | 0x00100000 | 0x00080000 |
| firmware | 0x00180000 | 0x07a80000 |
| kernel (nested under firmware) | 0x00180000 | 0x00400000 |
| ubi (nested under firmware) | 0x00580000 | 0x07680000 |

The live DTB explicitly describes `kernel` and `ubi` as child fixed
partitions of `firmware`:

- `firmware`: offset 0x00180000, size 0x07a80000.
- `kernel`: offset 0 within firmware, size 0x00400000.
- `ubi`: offset 0x00400000 within firmware, size 0x07680000.

The absolute child offsets are therefore 0x00180000 and 0x00580000.
The child sizes sum exactly to the firmware partition size. The running
system exposes the nested children as MTD4 and MTD5.

### NAND geometry and ECC observations

MTD sysfs reports:

- Erase block: 131,072 bytes.
- Page: 2,048 bytes.
- Subpage: 2,048 bytes.
- OOB: 64 bytes.
- ECC strength: 4 bits.
- ECC step size: 512 bytes.
- Bitflip threshold: 3.

The controller node is `mediatek,mt7621-nfc` and its status is `okay`.
The live DTB does not expose the queried ECC-mode properties. The sysfs
strength/step values are runtime observations; the precise ECC mode and
bad-block remapping implementation remain unverified. Do not infer NMBM or
BMT from geometry alone.

### Factory, MT7915 calibration, and MAC mapping

The live DTB maps `mediatek,mtd-eeprom = <0x18 0>` on
`/pcie@1e140000/pcie@1,0/wifi@0,0`. Phandle 0x18 resolves to
`/nand@1e003000/partitions/partition@100000`, whose label is
`factory`, offset is `0x00100000`, and size is `0x00080000`.
Therefore the DTB-referenced EEPROM source for this Wi-Fi node is the start
of the factory partition (offset zero within that partition). The equivalent
mapping for the second PHY has not yet been established.

The factory partition is marked compatible with `nvmem-cells` and has a
read-only property. Its `macaddr@8004` cell has offset `0x8004` and
length 6 bytes. No raw factory or calibration bytes were read or committed.

The live DTB's Ethernet nodes `mac@0` and `mac@1` both reference the same
`factory/macaddr@8004` cell (offset `0x8004`, length 6). The live vendor DTB
also sets `mac-address-increment = <0xfffffffd>` (-3) on `mac@1`; `mac@0`
uses the base cell. The candidate OpenWrt 24.10 DTS expresses this with the
`mac-base` fixed-layout NVMEM cell at index 0 for GMAC0 and index -3 for GMAC1.
The actual MAC octets were not read. The resulting addresses still require
validation against the compiled kernel/device-tree implementation.

## Important unresolved items

1. NAND ECC mode and whether the bootloader/kernel use NMBM, BMT, or another
   bad-block scheme.
2. Bootloader and kernel NAND initialization details, including any vendor
   remapping layer.
3. FIT is now identified as the current MTD4 container. Still unresolved:
   default configuration, embedded FDT, load/entry values, hash/signature
   policy, boot region/slot, and vendor bootloader acceptance rules.
4. Whether the live DTB is passed unchanged by the bootloader or modified at
   runtime by vendor code.
5. MT7915 EEPROM and precalibration handling for both PHYs in OpenWrt 24.10;
   the single observed DTB property must be reconciled with the dual-PHY
   hardware and the target kernel driver.
6. Whether the old `nand_do_upgrade` path is compatible with a 24.10 image.
7. Exact Ethernet switch/PHY topology and GPIO/LED/key wiring.

No raw factory or calibration bytes are part of this repository. No firmware
installation is authorized by the initial workflow.


### Boot environment and kernel-header observations

Read-only observations from the running device:

- `/etc/fw_env.config`: `/dev/mtd1 0x0 0x20000 0x20000`.
- `fw_printenv` reported `bootcmd=mtkautoboot` and `bootdelay=0`.
- A read-only 256-byte header inspection plus strings output identifies
  `/dev/mtd4` as an FIT (Flattened Image Tree) container. The FDT header
  `totalsize` is `0x002bb7b0`; the visible description is
  `MIPS OpenWrt FIT (Flattened Image Tree)`, with an `images/kernel-1` node
  describing `MIPS OpenWrt Linux-5.15.137`.
- FIT container identification does not yet reveal the default configuration,
  embedded FDT compatibility, load/entry values, hash/signature policy, or
  whether the vendor bootloader accepts a newly built OpenWrt FIT.
- The live NAND controller node did not expose `mediatek,nmbm` or
  `mediatek,bmt` properties in the inspected properties. This is not proof
  that no bootloader/vendor bad-block remapping is active; remapping remains
  unverified.

OpenWrt 24.10's I-O DATA WN-DEAX1800GR is useful only as a source-code
reference for MT7621/MT7915 patterns. Its NMBM/BMT ranges, factory layout,
EEPROM/precal sizes, and partition map are board-specific and must not be
copied to KT6.


### FIT structure follow-up

A read-only `strings` inspection confirms that `/dev/mtd4` is a FIT container.
The visible strings include `images`, `kernel-1`, `hash-1`, `hash-2`, `fdt-1`,
`configurations`, and property names `type`, `arch`, `compression`, `load`,
`entry`, and `default`. The kernel description is `MIPS OpenWrt Linux-5.15.137`.
The FIT header totalsize is `0x002bb7b0`. The router has no `dumpimage`,
`fdtget`, `mkimage`, or `fit_check_sign` executable. These strings do not
reveal actual property values, hash algorithms, or a signature policy.


## Candidate OpenWrt DTS

The initial candidate port is stored at
`openwrt-overlay/target/linux/ramips/dts/mt7621_vikoomlink_kt6.dts`.
It is derived from the decoded live DTB and the pinned OpenWrt v24.10.0
`mt7621.dtsi`, not copied from another router profile.

The candidate preserves the observed NAND partitions and geometry, switch
port map, GMAC0 fixed-link to switch CPU port 6, external WAN PHY at MDIO
address 4, PCIe1 MT7915 EEPROM reference, keys, and active-low LEDs. It
deliberately does not add NMBM/BMT settings because the live evidence does
not establish such a scheme. It also does not define a firmware image recipe
or sysupgrade handler.

The GitHub Actions workflow
`.github/workflows/kt6-dts-validation.yml` preprocesses and compiles this
candidate against the pinned OpenWrt source. A passing compile validates DTS
syntax and references only; it does not validate bootloader acceptance,
calibration correctness, NAND remapping, or upgrade safety.

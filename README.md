# OpenWrt KT6 Builder

Experimental OpenWrt 24.10 bring-up for the **Vikoomlink KT6 / AP114**
(MT7621 + MT7915), using GitHub Actions so no local build machine is required.

## Current phase: hardware audit complete; candidate DTS compiles on OpenWrt 24.10.8

The repository currently contains the live device tree blob captured from the
running vendor/OpenWrt installation at `hardware/kt6-live.dtb`.

The hardware-audit workflow validates the captured DTB and publishes a decoded DTS and audit report. The KT6 DTS candidate under `openwrt-overlay/` successfully preprocesses and compiles against OpenWrt `v24.10.8` in GitHub Actions; its generated DTB has been downloaded and structurally reviewed. Expanded automated hardware-property assertions are running separately. **No kernel image, firmware image, sysupgrade package is built, and no device is flashed or upgraded.**

A KT6 firmware image must not be produced until all of the following are
verified against the live device and vendor image/update path:

- exact NAND geometry, partition map, bad-block/remapping (NMBM/BMT) behavior;
- bootloader expectations, kernel container/format and boot arguments;
- factory/NVMEM layout, both MT7915 EEPROM/calibration paths and MAC offsets;
- safe sysupgrade handler and image size/UBI layout.

Do not install images for another MT7621 board, use `sysupgrade -F`, or write
raw flash partitions as a workaround.

## Repository layout

- `hardware/kt6-live.dtb` — captured live FDT (read-only reference input).
- `hardware/README.md` — capture provenance and known hardware observations.
- `hardware/kt6-hardware.json` — currently confirmed hardware facts and
  explicit unknowns.
- `scripts/audit_dtb.py` — deterministic DTB integrity and compatibility audit.
- `openwrt-overlay/target/linux/ramips/dts/mt7621_vikoomlink_kt6.dts` — initial candidate board DTS.
- `.github/workflows/hardware-audit.yml` — captured live-DTB validation.
- `.github/workflows/kt6-dts-validation.yml` — candidate DTS compile validation.
- `docs/BUILD_STATUS.md` — bring-up gates and next engineering tasks.

## Run

GitHub Actions runs on pushes, pull requests, and manual dispatch. Open the
**Actions** tab and inspect the **KT6 hardware audit** workflow. The decoded
DTS and audit report are uploaded as workflow artifacts.

The OpenWrt source baseline for candidate DTS validation is pinned to tag `v24.10.8`. The device definition
will be added only after the audit and boot/update format investigation are
complete.


## Release lifecycle note

The requested 24.10 baseline is now pinned to the latest published point release,
OpenWrt `v24.10.8`, for reproducible bring-up and compatibility validation. The 24.10
stable series reached end of security support in September 2026. Before any
field-ready image is produced, the project must either rebase the candidate
to a maintained stable series (currently 25.12) or explicitly document the
risk of remaining on an unsupported branch. Version 24.10.8 is therefore a bring-up baseline only; it is not a
security-maintained release. This does not authorize firmware installation.

# OpenWrt KT6 Builder

Experimental OpenWrt 24.10 bring-up for the **Vikoomlink KT6 / AP114**
(MT7621 + MT7915), using GitHub Actions so no local build machine is required.

## Current phase: hardware audit only

The repository currently contains the live device tree blob captured from the
running vendor/OpenWrt installation at `hardware/kt6-live.dtb`.

The first workflow validates that captured DTB and publishes a decoded DTS and
audit report. **It does not build firmware and does not flash or upgrade any
device.**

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
- `.github/workflows/hardware-audit.yml` — GitHub Actions validation workflow.
- `docs/BUILD_STATUS.md` — bring-up gates and next engineering tasks.

## Run

GitHub Actions runs on pushes, pull requests, and manual dispatch. Open the
**Actions** tab and inspect the **KT6 hardware audit** workflow. The decoded
DTS and audit report are uploaded as workflow artifacts.

The OpenWrt source baseline is pinned to tag `v24.10.0`. The device definition
will be added only after the audit and boot/update format investigation are
complete.

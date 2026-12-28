#!/usr/bin/env python3
"""Validate the captured KT6 live DTB and emit a decoded DTS audit artifact."""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DTB = ROOT / "hardware" / "kt6-live.dtb"
MANIFEST = ROOT / "hardware" / "kt6-hardware.json"
OUT = ROOT / "build"
EXPECTED_SHA256 = "f3801c566ec688775c340a9eae317dedc8df16f29088948bfee97d3e42df4831"
EXPECTED_SIZE = 12288
FDT_MAGIC = 0xD00DFEED


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def fdt_property(fdtget: str, name: str) -> list[str]:
    result = subprocess.run(
        [fdtget, "-t", "s", str(DTB), "/", name],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        fail(f"cannot read root DTB property {name!r}: {result.stderr.strip()}")
    return result.stdout.strip().split()


def main() -> int:
    if not DTB.is_file():
        fail(f"missing input DTB: {DTB}")
    if not MANIFEST.is_file():
        fail(f"missing hardware manifest: {MANIFEST}")

    data = DTB.read_bytes()
    if len(data) != EXPECTED_SIZE:
        fail(f"DTB size changed: expected {EXPECTED_SIZE}, got {len(data)}")
    if len(data) < 40:
        fail("file is too short to contain an FDT header")

    magic, total_size = struct.unpack(">II", data[:8])
    if magic != FDT_MAGIC:
        fail(f"invalid FDT magic: 0x{magic:08x}")
    if total_size != len(data):
        fail(f"FDT header total size {total_size} != file size {len(data)}")

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(f"DTB SHA-256 mismatch: {digest}")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["live_dtb"]["sha256"] != digest:
        fail("hardware manifest DTB hash does not match input")
    if manifest["live_dtb"]["size_bytes"] != len(data):
        fail("hardware manifest DTB size does not match input")

    dtc = shutil.which("dtc")
    fdtget = shutil.which("fdtget")
    if not dtc or not fdtget:
        fail("device-tree-compiler tools (dtc and fdtget) are not installed")

    compatible = fdt_property(fdtget, "compatible")
    model = fdt_property(fdtget, "model")
    required_compatible = {"vikoomlink,kt6", "mediatek,mt7621-soc"}
    missing = sorted(required_compatible.difference(compatible))
    if missing:
        fail(
            "root compatible property mismatch; "
            f"observed={compatible!r}, missing={missing!r}"
        )
    if "Vikoomlink-Kt6" not in model:
        fail(f"root model property mismatch; observed={model!r}")

    OUT.mkdir(parents=True, exist_ok=True)
    decoded = OUT / "kt6-live-decoded.dts"
    result = subprocess.run(
        [dtc, "-I", "dtb", "-O", "dts", "-o", str(decoded), str(DTB)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        fail("dtc failed:\\n" + result.stderr)

    dts = decoded.read_text(encoding="utf-8")
    optional = {
        "pcie_node_or_reference": "pcie" in dts.lower(),
        "mt76_compatible_reference": '"mediatek,mt76"' in dts,
        "nand_partitions_reference": "fixed-partitions" in dts,
    }
    report = {
        "status": "PASS",
        "board": manifest["board"],
        "dtb": {
            "path": "hardware/kt6-live.dtb",
            "size_bytes": len(data),
            "sha256": digest,
            "fdt_total_size": total_size,
        },
        "root_properties": {"compatible": compatible, "model": model},
        "optional_indicators": optional,
        "decoded_dts": "build/kt6-live-decoded.dts",
        "scope": "hardware audit only; no firmware built; no device modified",
    }
    (OUT / "kt6-audit-report.json").write_text(
        json.dumps(report, indent=2) + "\\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    if result.stderr.strip():
        print("dtc warnings:\\n" + result.stderr, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

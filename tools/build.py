#!/usr/bin/env python3
"""Build the Casual Mode release zip.

Usage:
    python3 tools/build.py

Zips src/datapack/ into dist/CasualMode-<VERSION>-mc26.3.zip with pack.mcmeta at
the zip root. The zip is reproducible: file order, timestamps and permissions are
fixed, so building twice gives byte-identical output.
Python 3.10+, standard library only.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

VERSION = "1.0.0"
MINECRAFT_VERSION = "26.3"

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "datapack"
DIST = ROOT / "dist"

FIXED_TIMESTAMP = (2026, 9, 15, 0, 0, 0)


def main() -> int:
    if not (SOURCE / "pack.mcmeta").is_file():
        print(f"error: {SOURCE / 'pack.mcmeta'} is missing", file=sys.stderr)
        return 1

    DIST.mkdir(exist_ok=True)
    target = DIST / f"CasualMode-{VERSION}-mc{MINECRAFT_VERSION}.zip"
    files = sorted(p for p in SOURCE.rglob("*") if p.is_file())

    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            name = path.relative_to(SOURCE).as_posix()
            info = zipfile.ZipInfo(name, date_time=FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())

    print(f"built {target.relative_to(ROOT)} ({len(files)} files, {target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

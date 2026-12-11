#!/usr/bin/env python3
"""Build the complete Skill archive, copy original templates, and write SHA-256 sums."""

import argparse
import hashlib
import shutil
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", "build", "dist", ".venv", "__pycache__"}


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-zip", type=Path, required=True)
    parser.add_argument("--version", default="1.0.0")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "dist")
    args = parser.parse_args()
    if not args.original_zip.is_file():
        parser.error(f"Original archive does not exist: {args.original_zip}")

    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    skill_archive = output / f"wechat-red-packet-cover-skill-v{args.version}.zip"
    original_archive = output / "wechat-red-packet-cover-originals-2026.zip"

    with zipfile.ZipFile(skill_archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as archive:
        for path in sorted(PROJECT_ROOT.rglob("*")):
            relative = path.relative_to(PROJECT_ROOT)
            if not path.is_file() or path.name == ".DS_Store" or path.suffix in {".pyc", ".pyo"}:
                continue
            if any(part in EXCLUDED for part in relative.parts) or path.resolve().is_relative_to(output):
                continue
            archive.write(path, Path("wechat-red-packet-cover") / relative)

    shutil.copyfile(args.original_zip, original_archive)
    lines = [f"{digest(path)}  {path.name}" for path in (skill_archive, original_archive)]
    sums = output / "SHA256SUMS.txt"
    sums.write_text("\n".join(lines) + "\n")
    for path in (skill_archive, original_archive, sums):
        print(f"{path.name}: {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

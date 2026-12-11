#!/usr/bin/env python3
"""Validate WeChat red packet cover images, videos, and PNG sequence archives."""

import argparse
import io
import json
import shutil
import subprocess
import zipfile
from fractions import Fraction
from pathlib import Path, PurePosixPath

from PIL import Image

KB = 1024
MB = 1024 * KB

STATIC_SPECS = {
    "cover": ((957, 1278), {".png", ".jpg", ".jpeg"}, 500 * KB),
    "cover-pendant": ((1053, 1746), {".png"}, 300 * KB),
    "bubble-pendant": ((480, 384), {".png"}, 300 * KB),
    "detail": ((957, 1278), {".png", ".jpg", ".jpeg"}, 500 * KB),
    "story": ((750, 1250), {".png", ".jpg", ".jpeg"}, 300 * KB),
}
SEQUENCE_SPECS = {
    "cover-sequence": ((957, 1278), 50 * MB),
    "cover-pendant-sequence": ((1053, 1746), 20 * MB),
    "detail-sequence": ((957, 1278), 50 * MB),
}


class Report:
    def __init__(self):
        self.entries = []

    def check(self, condition, success, failure):
        self.entries.append(("PASS" if condition else "FAIL", success if condition else failure))

    def warn(self, message):
        self.entries.append(("WARN", message))

    @property
    def failures(self):
        return sum(level == "FAIL" for level, _ in self.entries)

    def print(self, path):
        print(f"Checking: {path}")
        for level, message in self.entries:
            print(f"[{level}] {message}")
        print(f"Result: {'FAIL' if self.failures else 'PASS'} ({self.failures} failure(s))")


def verify_static(kind, path, report):
    dimensions, extensions, max_size = STATIC_SPECS[kind]
    report.check(path.is_file(), "File exists", "File does not exist")
    if not path.is_file():
        return
    report.check(path.suffix.lower() in extensions, f"Extension is allowed: {path.suffix}", f"Expected extensions: {sorted(extensions)}")
    report.check(path.stat().st_size <= max_size, f"File size {path.stat().st_size} bytes is within {max_size} bytes", f"File size {path.stat().st_size} exceeds {max_size} bytes")
    try:
        with Image.open(path) as image:
            image.load()
            report.check(image.size == dimensions, f"Dimensions are {image.size[0]}×{image.size[1]}", f"Expected {dimensions[0]}×{dimensions[1]}, got {image.size[0]}×{image.size[1]}")
            expected_format = "PNG" if extensions == {".png"} else "PNG/JPEG"
            actual_format = image.format
            report.check(actual_format in {"PNG", "JPEG"}, f"Image format is {actual_format}", f"Expected {expected_format}, got {actual_format}")
            if kind in {"cover-pendant", "bubble-pendant"}:
                rgba = image.convert("RGBA")
                alpha = rgba.getchannel("A")
                report.check(alpha.getextrema()[0] < 255, "Image contains transparent pixels", "Pendant image has no transparent pixels")
                if kind == "bubble-pendant":
                    forbidden = rgba.crop((0, 96, 480, 312)).getchannel("A")
                    report.check(forbidden.getextrema()[1] == 0, "Forbidden region (0,96)–(480,312) is empty", "Forbidden region contains visible pixels")
    except Exception as exc:
        report.check(False, "", f"Cannot decode image: {exc}")


def verify_sequence(kind, path, report):
    dimensions, max_size = SEQUENCE_SPECS[kind]
    report.check(path.is_file(), "Archive exists", "Archive does not exist")
    if not path.is_file():
        return
    report.check(path.suffix.lower() == ".zip", "Archive has .zip extension", "Expected a .zip archive")
    report.check(path.stat().st_size <= max_size, f"ZIP size {path.stat().st_size} bytes is within {max_size} bytes", f"ZIP size exceeds {max_size} bytes")
    try:
        with zipfile.ZipFile(path) as archive:
            files = [info for info in archive.infolist() if not info.is_dir()]
            report.check(24 <= len(files) <= 72, f"Archive contains {len(files)} frames", f"Expected 24–72 frames, got {len(files)}")
            report.check(sum(info.file_size for info in files) <= 2 * 1024 * MB, "Uncompressed size is reasonable", "Uncompressed archive exceeds 2GiB safety limit")
            names = sorted(info.filename for info in files)
            expected = [f"{index:05d}.png" for index in range(1, len(files) + 1)]
            report.check(names == expected, "Frame names are continuous five-digit PNG filenames", f"Expected {expected[0]} through {expected[-1]} at archive root")
            for info in files:
                if PurePosixPath(info.filename).name != info.filename:
                    report.check(False, "", f"Nested frame path is not allowed: {info.filename}")
                    continue
                try:
                    with Image.open(io.BytesIO(archive.read(info))) as image:
                        image.load()
                        if image.format != "PNG" or image.size != dimensions:
                            report.check(False, "", f"{info.filename}: expected PNG {dimensions}, got {image.format} {image.size}")
                except Exception as exc:
                    report.check(False, "", f"{info.filename}: cannot decode frame: {exc}")
            if all(entry[0] != "FAIL" or "Archive contains" in entry[1] for entry in report.entries):
                report.check(True, f"All frames decode as PNG {dimensions[0]}×{dimensions[1]}", "")
    except zipfile.BadZipFile as exc:
        report.check(False, "", f"Invalid ZIP archive: {exc}")


def frame_rate(stream):
    value = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return 0.0


def probe_video(path):
    executable = shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("ffprobe is required for video validation")
    completed = subprocess.run(
        [executable, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def verify_video(kind, path, report):
    report.check(path.is_file(), "Video exists", "Video does not exist")
    if not path.is_file():
        return
    report.check(path.suffix.lower() == ".mp4", "Video has .mp4 extension", "Expected an .mp4 file")
    try:
        data = probe_video(path)
        stream = next(item for item in data["streams"] if item.get("codec_type") == "video")
        duration = float(stream.get("duration") or data["format"].get("duration") or 0)
        width, height = int(stream["width"]), int(stream["height"])
        bit_rate_value = stream.get("bit_rate") or data["format"].get("bit_rate")
        bit_rate = int(bit_rate_value) if bit_rate_value else None
        report.check(stream.get("codec_name") == "h264", f"Codec is {stream.get('codec_name')}", f"Expected H.264/AVC, got {stream.get('codec_name')}")
        if kind == "story-video":
            report.check(path.stat().st_size <= 10 * MB, "Video is within 10MiB", "Video exceeds 10MiB")
            report.check(0 < duration <= 15, f"Duration is {duration:.3f}s", f"Expected ≤15s, got {duration:.3f}s")
            report.check(width >= 720, f"Width is {width}px", f"Expected width ≥720px, got {width}px")
            ratio = width / height
            report.check(3 / 5 <= ratio <= 16 / 9, f"Aspect ratio is {ratio:.4f}", "Expected aspect ratio between 3:5 and 16:9")
            report.check(bit_rate is not None and bit_rate <= 1_600_000, f"Bit rate is {bit_rate}bit/s", f"Expected ≤1600kbit/s, got {bit_rate}")
        else:
            report.check(path.stat().st_size <= 20 * MB, "Video is within 20MiB", "Video exceeds 20MiB")
            report.check(1 <= duration <= 3, f"Duration is {duration:.3f}s", f"Expected 1–3s, got {duration:.3f}s")
            fps = frame_rate(stream)
            report.check(0 < fps <= 30, f"Frame rate is {fps:.3f}fps", f"Expected ≤30fps, got {fps:.3f}")
            report.check(stream.get("pix_fmt") == "yuv420p", f"Pixel format is {stream.get('pix_fmt')}", f"Expected yuv420p, got {stream.get('pix_fmt')}")
            report.check(bit_rate is not None and bit_rate <= 3_000_000, f"Bit rate is {bit_rate}bit/s", f"Expected ≤3000kbit/s, got {bit_rate}")
            report.check(width * height <= 2160 * 3840, f"Resolution is {width}×{height}", "Resolution exceeds the documented 4K pixel count")
            if abs(width / height - 3 / 4) > 0.01:
                report.warn(f"Aspect ratio {width/height:.4f} differs from the recommended 3:4")
    except Exception as exc:
        report.check(False, "", f"Cannot inspect video: {exc}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=sorted([*STATIC_SPECS, *SEQUENCE_SPECS, "cover-video", "detail-video", "story-video"]))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    report = Report()
    if args.kind in STATIC_SPECS:
        verify_static(args.kind, args.path, report)
    elif args.kind in SEQUENCE_SPECS:
        verify_sequence(args.kind, args.path, report)
    else:
        verify_video(args.kind, args.path, report)
    report.print(args.path)
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

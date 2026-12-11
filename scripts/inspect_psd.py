#!/usr/bin/env python3
"""Inspect PSD canvases, layers, smart objects, and embedded PSD/PSB files."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from psd_tools import PSDImage


def safe_name(value):
    return re.sub(r"[^\w.-]+", "_", value).strip("_") or "preview"


def save_preview(document, directory, name):
    if directory is None:
        return None
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{safe_name(name)}.png"
    document.composite().save(path)
    return str(path)


def describe_layer(layer, seen, previews_dir, prefix):
    item = {
        "name": layer.name,
        "kind": layer.kind,
        "bbox": list(layer.bbox),
        "size": [layer.width, layer.height],
        "visible": layer.visible,
        "opacity": layer.opacity,
    }
    if layer.is_group():
        item["children"] = [
            describe_layer(child, seen, previews_dir, prefix)
            for child in layer
        ]
        return item

    if layer.kind == "smartobject":
        smart = layer.smart_object
        unique_id = str(smart.unique_id)
        item["smart_object"] = {
            "filename": smart.filename,
            "filetype": smart.filetype,
            "filesize": smart.filesize,
            "unique_id": unique_id,
        }
        if unique_id in seen:
            item["smart_object"]["embedded_duplicate"] = True
            return item
        seen.add(unique_id)
        if smart.is_psd:
            try:
                with smart.open() as stream:
                    embedded = PSDImage.open(stream)
                digest = hashlib.sha1(unique_id.encode()).hexdigest()[:8]
                item["smart_object"]["embedded"] = describe_document(
                    embedded,
                    f"{prefix}-{layer.name}-{digest}",
                    seen,
                    previews_dir,
                    include_source=False,
                )
            except (ValueError, OSError) as exc:
                item["smart_object"]["embedded_error"] = str(exc)
    return item


def describe_document(document, name, seen=None, previews_dir=None, include_source=True):
    seen = seen if seen is not None else set()
    result = {
        "canvas": [document.width, document.height],
        "color_mode": str(document.color_mode),
        "depth": document.depth,
        "layers": [
            describe_layer(layer, seen, previews_dir, name)
            for layer in document
        ],
    }
    preview = save_preview(document, previews_dir, name)
    if preview:
        result["preview"] = preview
    if not include_source:
        result.pop("depth", None)
    return result


def inspect_file(path, previews_dir):
    document = PSDImage.open(path)
    seen = set()
    result = describe_document(
        document,
        path.stem,
        seen=seen,
        previews_dir=previews_dir,
    )
    result["source"] = path.name
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="PSD/PSB file or directory")
    parser.add_argument("--output", type=Path, required=True, help="JSON report path")
    parser.add_argument("--previews", type=Path, help="Optional preview directory")
    args = parser.parse_args()

    if args.input.is_dir():
        files = sorted(
            path for path in args.input.rglob("*")
            if path.is_file() and path.suffix.lower() in {".psd", ".psb"}
        )
    elif args.input.is_file():
        files = [args.input]
    else:
        parser.error(f"Input does not exist: {args.input}")
    if not files:
        parser.error("No PSD or PSB files found")

    report = {
        str(path.relative_to(args.input)) if args.input.is_dir() else path.name: inspect_file(path, args.previews)
        for path in files
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Inspected {len(files)} file(s)")
    print(f"Report: {args.output}")
    if args.previews:
        print(f"Previews: {args.previews}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

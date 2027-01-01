#!/usr/bin/env python3
"""Fix camera 9999 -> 0001 filename rollovers non-destructively."""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

MEDIA_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".heic",
    ".arw", ".cr2", ".cr3", ".nef", ".dng", ".raf", ".orf", ".rw2",
    ".mp4", ".mov", ".mxf",
}


def collect_media(source_dir: Path) -> list[Path]:
    files = [p for p in source_dir.rglob("*") if p.is_file() and p.suffix.lower() in MEDIA_EXTS]
    files.sort(key=lambda p: (p.stat().st_mtime, p.name.lower()))
    return files


def rename_with_sequence(
    source_dir: Path,
    output_dir: Path,
    start: int = 1,
    pad: int = 5,
    dry_run: bool = False,
    manifest_path: Path | None = None,
) -> list[dict[str, str]]:
    files = collect_media(source_dir)
    records: list[dict[str, str]] = []
    for idx, src in enumerate(files, start=start):
        new_name = f"{idx:0{pad}d}_{src.name}"
        dest = output_dir / new_name
        records.append({"sequence": str(idx), "original": src.name, "output": new_name})
        if not dry_run:
            output_dir.mkdir(parents=True, exist_ok=True)
            if not dest.exists():
                shutil.copy2(src, dest)
    if manifest_path and not dry_run:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        with manifest_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["sequence", "original", "output"])
            writer.writeheader()
            writer.writerows(records)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy camera media in chronological order with sequential prefixes to fix 9999 -> 0001 rollovers.")
    parser.add_argument("source", type=Path, help="Source folder containing camera files")
    parser.add_argument("output", type=Path, help="Destination folder for sequentially prefixed copies")
    parser.add_argument("--start", type=int, default=1, help="Starting sequence number (default: 1)")
    parser.add_argument("--pad", type=int, default=5, help="Zero-padding width (default: 5)")
    parser.add_argument("--manifest", type=Path, default=None, help="Optional CSV mapping output path")
    parser.add_argument("--dry-run", action="store_true", help="Preview count without copying files")
    args = parser.parse_args()
    if not args.source.is_dir():
        raise SystemExit(f"Error: source directory does not exist: {args.source}")
    records = rename_with_sequence(args.source, args.output, start=args.start, pad=args.pad, dry_run=args.dry_run, manifest_path=args.manifest)
    mode = "[DRY RUN] " if args.dry_run else ""
    print(f"{mode}Processed {len(records)} file(s) -> {args.output}")


if __name__ == "__main__":
    main()

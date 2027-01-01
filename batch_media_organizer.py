#!/usr/bin/env python3
"""Non-destructive media organizer for photo and video camera dumps."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path

JPG_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
RAW_EXTS = {".arw", ".cr2", ".cr3", ".nef", ".dng", ".raf", ".orf", ".rw2"}
VIDEO_EXTS = {".mp4", ".mov", ".mxf", ".avi", ".mkv", ".mts"}


def classify_file(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in JPG_EXTS:
        return "Photos/JPG"
    if ext in RAW_EXTS:
        return "Photos/RAW"
    if ext in VIDEO_EXTS:
        return "Video"
    return None


def organize_media(source_dir: Path, output_dir: Path, by_date: bool = False, dry_run: bool = False) -> dict:
    summary = {
        "source": str(source_dir),
        "output": str(output_dir),
        "dry_run": dry_run,
        "copied": 0,
        "skipped_existing": 0,
        "ignored": 0,
        "categories": {"Photos/JPG": 0, "Photos/RAW": 0, "Video": 0},
    }
    for file_path in sorted(source_dir.rglob("*")):
        if not file_path.is_file():
            continue
        category = classify_file(file_path)
        if category is None:
            summary["ignored"] += 1
            continue
        if by_date:
            date_folder = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d")
            target_dir = output_dir / date_folder / category
        else:
            target_dir = output_dir / category
        target_path = target_dir / file_path.name
        if target_path.exists():
            summary["skipped_existing"] += 1
            continue
        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, target_path)
        summary["copied"] += 1
        summary["categories"][category] += 1
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Non-destructively organize photo/video dumps into JPG, RAW, and Video folders.")
    parser.add_argument("source", type=Path, help="Source folder containing camera media")
    parser.add_argument("output", type=Path, help="Destination folder for organized copies")
    parser.add_argument("--by-date", action="store_true", help="Group files into YYYY-MM-DD subfolders before media type")
    parser.add_argument("--dry-run", action="store_true", help="Preview counts without copying any files")
    parser.add_argument("--report", type=Path, default=None, help="Optional path to write a JSON summary report")
    args = parser.parse_args()
    if not args.source.is_dir():
        raise SystemExit(f"Error: source directory does not exist: {args.source}")
    summary = organize_media(args.source, args.output, by_date=args.by_date, dry_run=args.dry_run)
    print(json.dumps(summary, indent=2))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Non-destructive photo culling and RAW+JPG selection copier."""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

RAW_EXTS = {".arw", ".cr2", ".cr3", ".nef", ".dng", ".raf", ".orf", ".rw2"}


def load_selected_stems(list_file: Path) -> list[str]:
    stems: list[str] = []
    if list_file.suffix.lower() == ".csv":
        with list_file.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.reader(handle):
                for cell in row:
                    value = cell.strip()
                    if value:
                        stems.append(Path(value).stem.lower())
                        break
    else:
        for line in list_file.read_text(encoding="utf-8-sig").splitlines():
            value = line.strip()
            if value and not value.startswith("#"):
                stems.append(Path(value).stem.lower())
    return list(dict.fromkeys(stems))


def copy_selected(source_dir: Path, list_file: Path, output_dir: Path, include_raw: bool = False, dry_run: bool = False) -> tuple[int, list[str]]:
    selected_stems = load_selected_stems(list_file)
    index: dict[str, list[Path]] = {}
    for file_path in source_dir.rglob("*"):
        if file_path.is_file():
            index.setdefault(file_path.stem.lower(), []).append(file_path)
    copied = 0
    missing: list[str] = []
    for stem in selected_stems:
        matches = index.get(stem, [])
        if not matches:
            missing.append(stem)
            continue
        for src in matches:
            if not include_raw and src.suffix.lower() in RAW_EXTS:
                continue
            dest = output_dir / src.name
            if not dry_run:
                output_dir.mkdir(parents=True, exist_ok=True)
                if not dest.exists():
                    shutil.copy2(src, dest)
            copied += 1
    return copied, missing


def main() -> None:
    parser = argparse.ArgumentParser(description="Copy selected photos (and optional companion RAWs) without modifying originals.")
    parser.add_argument("source", type=Path, help="Folder containing original photos")
    parser.add_argument("selection_list", type=Path, help="TXT or CSV file of selected filenames")
    parser.add_argument("output", type=Path, help="Destination folder (e.g., Selected)")
    parser.add_argument("--include-raw", action="store_true", help="Also copy matching RAW files (.ARW, .CR3, .NEF, .DNG, etc.)")
    parser.add_argument("--dry-run", action="store_true", help="Show how many files would be copied without writing anything")
    args = parser.parse_args()
    if not args.source.is_dir():
        raise SystemExit(f"Error: source directory does not exist: {args.source}")
    if not args.selection_list.is_file():
        raise SystemExit(f"Error: selection list file does not exist: {args.selection_list}")
    copied, missing = copy_selected(args.source, args.selection_list, args.output, include_raw=args.include_raw, dry_run=args.dry_run)
    mode = "[DRY RUN] " if args.dry_run else ""
    print(f"{mode}Matched & copied: {copied} file(s) -> {args.output}")
    if missing:
        print(f"Missing ({len(missing)}): {', '.join(missing[:20])}")


if __name__ == "__main__":
    main()

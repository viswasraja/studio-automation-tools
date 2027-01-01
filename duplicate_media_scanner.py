#!/usr/bin/env python3
"""Read-only duplicate media detector using file size + SHA-256 hashing."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

CHUNK_SIZE = 1024 * 1024


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(root_dir: Path) -> dict:
    by_size: dict[int, list[Path]] = defaultdict(list)
    total_files = 0
    for file_path in sorted(root_dir.rglob("*")):
        if file_path.is_file():
            total_files += 1
            by_size[file_path.stat().st_size].append(file_path)
    duplicate_groups: list[dict] = []
    wasted_bytes = 0
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for path in paths:
            by_hash[sha256_file(path)].append(path)
        for file_hash, matches in by_hash.items():
            if len(matches) > 1:
                wasted_bytes += size * (len(matches) - 1)
                duplicate_groups.append({
                    "sha256": file_hash,
                    "size_bytes": size,
                    "files": [str(p) for p in matches],
                })
    return {
        "scanned_dir": str(root_dir),
        "total_files": total_files,
        "duplicate_groups": len(duplicate_groups),
        "reclaimable_bytes": wasted_bytes,
        "groups": duplicate_groups,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan a shoot directory for exact duplicate files using size + SHA-256.")
    parser.add_argument("directory", type=Path, help="Root folder to scan")
    parser.add_argument("--report", type=Path, default=None, help="Optional JSON report output path")
    args = parser.parse_args()
    if not args.directory.is_dir():
        raise SystemExit(f"Error: directory does not exist: {args.directory}")
    result = find_duplicates(args.directory)
    print(json.dumps(result, indent=2))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

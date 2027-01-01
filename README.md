# Studio Automation Tools

Open-source, offline-first Python CLI utilities for photography and videography studios to automate post-shoot file organization, camera rollover sorting, culling selection copies, and duplicate audits.

- **Zero external dependencies** — runs on standard Python 3.10+
- **Non-destructive by default** — copies files while preserving original filenames and timestamps; never deletes or overwrites source media
- **Dry-run previews & JSON/CSV reports** — verify counts before copying anything

---

## Included Tools

### 1. `batch_media_organizer.py`
Sorts camera card dumps into structured folders (`Photos/JPG`, `Photos/RAW`, and `Video`), with optional `YYYY-MM-DD` date grouping and a JSON summary report.

```bash
python batch_media_organizer.py "D:/Shoots/Wedding_Raw" "D:/Shoots/Organized" --by-date --dry-run
python batch_media_organizer.py "D:/Shoots/Wedding_Raw" "D:/Shoots/Organized" --by-date --report summary.json
```

### 2. `selection_copier.py`
Reads a client selection list (`.txt` or `.csv`, with or without extensions) and copies matching photos into a `Selected` folder. Add `--include-raw` to automatically pull companion RAW files alongside selected JPGs.

```bash
python selection_copier.py "D:/Shoots/Event_JPGs" selected_list.txt "D:/Shoots/Selected" --dry-run
python selection_copier.py "D:/Shoots/Event_All" selected_list.csv "D:/Shoots/Selected" --include-raw
```

### 3. `rollover_renamer.py`
Fixes camera `9999 -> 0001` filename rollovers by copying media in chronological order with zero-padded sequential prefixes (`00001_DSC09999.JPG`, `00002_DSC00001.JPG`) and an optional CSV rename manifest.

```bash
python rollover_renamer.py "D:/Shoots/Wedding_Card" "D:/Shoots/Ordered" --manifest rename_map.csv --dry-run
python rollover_renamer.py "D:/Shoots/Wedding_Card" "D:/Shoots/Ordered" --manifest rename_map.csv
```

### 4. `duplicate_media_scanner.py`
Read-only duplicate photo and video detector using fast file-size grouping followed by SHA-256 hashing across nested shoot folders, with optional JSON audit reports.

```bash
python duplicate_media_scanner.py "D:/Shoots/Backup" --report duplicates.json
```

---

## Running Tests

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```

## Requirements

- Python 3.10 or newer (no `pip install` required)

## License

Released under the [MIT License](LICENSE).

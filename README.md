# Studio Automation Tools

Open-source, offline-first Python CLI utilities for photography and videography studios to automate repetitive post-shoot file organization and client selection workflows.

- **Zero external dependencies** — runs on standard Python 3.10+
- **Non-destructive by default** — copies files while preserving original filenames and timestamps; never deletes or overwrites source media
- **Dry-run previews** — verify file counts before copying anything

---

## Included Tools

### 1. `batch_media_organizer.py`
Sorts camera card dumps into structured folders (`Photos/JPG`, `Photos/RAW`, and `Video`), with optional `YYYY-MM-DD` date grouping and a JSON summary report.

```bash
# Preview what will be organized (no files copied)
python batch_media_organizer.py "D:/Shoots/Wedding_Raw" "D:/Shoots/Organized" --by-date --dry-run

# Copy files into organized folders and save a summary report
python batch_media_organizer.py "D:/Shoots/Wedding_Raw" "D:/Shoots/Organized" --by-date --report summary.json
```

Supported formats:
- **JPG / Web:** `.jpg`, `.jpeg`, `.png`, `.webp`, `.heic`
- **RAW:** `.arw`, `.cr2`, `.cr3`, `.nef`, `.dng`, `.raf`, `.orf`, `.rw2`
- **Video:** `.mp4`, `.mov`, `.mxf`, `.avi`, `.mkv`, `.mts`

---

### 2. `selection_copier.py`
Reads a client selection list (`.txt` or `.csv`, with or without extensions) and non-destructively copies matching photos into a `Selected` folder. Add `--include-raw` to automatically pull companion RAW files alongside selected JPGs.

```bash
# Preview matched and missing filenames
python selection_copier.py "D:/Shoots/Event_JPGs" selected_list.txt "D:/Shoots/Selected" --dry-run

# Copy selected JPGs plus matching RAW files
python selection_copier.py "D:/Shoots/Event_All" selected_list.csv "D:/Shoots/Selected" --include-raw
```

Example `selected_list.txt`:
```text
DSC04120.JPG
DSC04125
DSC04189.JPG
```

---

## Requirements

- Python 3.10 or newer (no `pip install` required)

## Roadmap

- EXIF-based camera body and lens sorting
- Camera `9999 -> 0001` sequence rollover helpers
- Automated contact-sheet PDF generation for offline client review

## License

Released under the [MIT License](LICENSE).

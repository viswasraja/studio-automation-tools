import os
import tempfile
import unittest
from pathlib import Path

from batch_media_organizer import organize_media
from duplicate_media_scanner import find_duplicates
from rollover_renamer import rename_with_sequence
from selection_copier import copy_selected


class TestStudioAutomationTools(unittest.TestCase):
    def test_batch_media_organizer_copies_by_category(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            out = Path(tmp) / "out"
            src.mkdir()
            (src / "DSC0001.JPG").write_bytes(b"jpg-data")
            (src / "DSC0001.ARW").write_bytes(b"raw-data")
            (src / "CLIP01.MP4").write_bytes(b"vid-data")
            (src / "notes.txt").write_text("ignore me", encoding="utf-8")
            summary = organize_media(src, out, by_date=False, dry_run=False)
            self.assertEqual(summary["copied"], 3)
            self.assertEqual(summary["ignored"], 1)
            self.assertTrue((out / "Photos/JPG/DSC0001.JPG").exists())
            self.assertTrue((out / "Photos/RAW/DSC0001.ARW").exists())
            self.assertTrue((out / "Video/CLIP01.MP4").exists())

    def test_selection_copier_respects_include_raw_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            out = Path(tmp) / "selected"
            src.mkdir()
            (src / "DSC0100.JPG").write_bytes(b"jpg")
            (src / "DSC0100.ARW").write_bytes(b"raw")
            sel = Path(tmp) / "list.txt"
            sel.write_text("DSC0100.JPG\nMISSING_999\n", encoding="utf-8")
            copied, missing = copy_selected(src, sel, out, include_raw=True)
            self.assertEqual(copied, 2)
            self.assertEqual(missing, ["missing_999"])
            self.assertTrue((out / "DSC0100.JPG").exists())
            self.assertTrue((out / "DSC0100.ARW").exists())

    def test_rollover_renamer_orders_chronologically(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            out = Path(tmp) / "ordered"
            src.mkdir()
            f_old = src / "DSC09999.JPG"
            f_new = src / "DSC00001.JPG"
            f_old.write_bytes(b"old")
            f_new.write_bytes(b"new")
            os.utime(f_old, (1700000000, 1700000000))
            os.utime(f_new, (1700000100, 1700000100))
            records = rename_with_sequence(src, out, start=1, pad=5)
            self.assertEqual([r["output"] for r in records], ["00001_DSC09999.JPG", "00002_DSC00001.JPG"])

    def test_duplicate_media_scanner_detects_exact_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "shoot"
            (root / "card_a").mkdir(parents=True)
            (root / "card_b").mkdir(parents=True)
            (root / "card_a" / "IMG_01.JPG").write_bytes(b"same-bytes-12345")
            (root / "card_b" / "IMG_01_copy.JPG").write_bytes(b"same-bytes-12345")
            (root / "card_b" / "IMG_02.JPG").write_bytes(b"unique-bytes")
            report = find_duplicates(root)
            self.assertEqual(report["total_files"], 3)
            self.assertEqual(report["duplicate_groups"], 1)
            self.assertEqual(report["reclaimable_bytes"], len(b"same-bytes-12345"))


if __name__ == "__main__":
    unittest.main()

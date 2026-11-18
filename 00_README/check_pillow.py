#!/usr/bin/env python3
"""
check_pillow.py — P7: Parser-level detection and openability using Pillow.

Opens each of the 270 corrupted files with Pillow, records:
- detected format
- whether open() succeeded
- whether verify() succeeded
- exception text if any

Saves to 06_RAW_RESULTS/pillow_before_repair.csv
"""

import csv
import os
import sys
import time
import time
import traceback

from PIL import Image

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
CORRUPTED_DIR = os.path.join(PROJECT_ROOT, "03_WORKING_COPY") if os.path.exists(os.path.join(PROJECT_ROOT, "03_WORKING_COPY")) else os.path.join(PROJECT_ROOT, "03_CORRUPTED")
RAW_DIR = os.path.join(PROJECT_ROOT, "05_RAW_RESULTS") if os.path.exists(os.path.join(PROJECT_ROOT, "05_RAW_RESULTS")) else os.path.join(PROJECT_ROOT, "06_RAW_RESULTS")
CORRUPTION_MANIFEST = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "corruption_manifest.csv")

LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]

FORMAT_TO_PILLOW = {
    "JPEG": "JPEG",
    "PNG": "PNG",
    "BMP": "BMP",
}


def main():
    os.makedirs(RAW_DIR, exist_ok=True)

    # Load corruption manifest.
    with open(CORRUPTION_MANIFEST, "r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    gt_lookup = {}
    for row in corr_rows:
        gt_lookup[(row["level"], row["filename"])] = row["format"]

    results = []
    start = time.time()

    for level in LEVELS:
        level_dir = os.path.join(CORRUPTED_DIR, level)
        files = sorted(os.listdir(level_dir))

        for filename in files:
            filepath = os.path.join(level_dir, filename)
            gt_format = gt_lookup.get((level, filename), "UNKNOWN")
            expected_pil = FORMAT_TO_PILLOW.get(gt_format, "")

            open_success = False
            verify_success = False
            detected_format = ""
            error_text = ""

            # Try to open.
            try:
                img = Image.open(filepath)
                detected_format = img.format or ""
                open_success = True

                # Try to verify.
                try:
                    img.verify()
                    verify_success = True
                except Exception as ve:
                    error_text = str(ve)
                finally:
                    img.close()

            except Exception as oe:
                error_text = str(oe)

            format_correct = (detected_format == expected_pil)

            results.append({
                "level": level,
                "filename": filename,
                "format": gt_format,
                "expected_pillow_format": expected_pil,
                "detected_format": detected_format,
                "format_correct": format_correct,
                "open_success": open_success,
                "verify_success": verify_success,
                "error": error_text,
            })

    elapsed = time.time() - start

    # Write CSV.
    csv_path = os.path.join(RAW_DIR, "pillow_before_repair.csv")
    fieldnames = [
        "level", "filename", "format", "expected_pillow_format",
        "detected_format", "format_correct", "open_success",
        "verify_success", "error",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Summary.
    total = len(results)
    opened = sum(1 for r in results if r["open_success"])
    verified = sum(1 for r in results if r["verify_success"])
    fmt_correct = sum(1 for r in results if r["format_correct"])

    print(f"Pillow check complete: {total} files tested in {elapsed:.2f}s")
    print(f"Open success: {opened}/{total}")
    print(f"Verify success: {verified}/{total}")
    print(f"Format correct: {fmt_correct}/{total}")
    print()

    for level in LEVELS:
        lr = [r for r in results if r["level"] == level]
        lo = sum(1 for r in lr if r["open_success"])
        lv = sum(1 for r in lr if r["verify_success"])
        print(f"  {level}: open={lo}/{len(lr)}, verify={lv}/{len(lr)}")

    print()
    for fmt in ["JPEG", "PNG", "BMP"]:
        for level in LEVELS:
            subset = [r for r in results if r["format"] == fmt and r["level"] == level]
            so = sum(1 for r in subset if r["open_success"])
            sv = sum(1 for r in subset if r["verify_success"])
            print(f"  {fmt} {level}: open={so}/{len(subset)}, verify={sv}/{len(subset)}")

    print(f"\nCSV output: {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

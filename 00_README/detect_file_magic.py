#!/usr/bin/env python3
"""
detect_file_magic.py — P6: Signature-based detection using python-magic (libmagic).

Runs libmagic on all 270 corrupted files and saves:
- Raw text output to 06_RAW_RESULTS/file_command_detection.txt
- Structured CSV to 06_RAW_RESULTS/file_detection.csv
"""

import csv
import os
import sys
import time
import time

import magic

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
CORRUPTED_DIR = os.path.join(PROJECT_ROOT, "03_WORKING_COPY") if os.path.exists(os.path.join(PROJECT_ROOT, "03_WORKING_COPY")) else os.path.join(PROJECT_ROOT, "03_CORRUPTED")
RAW_DIR = os.path.join(PROJECT_ROOT, "05_RAW_RESULTS") if os.path.exists(os.path.join(PROJECT_ROOT, "05_RAW_RESULTS")) else os.path.join(PROJECT_ROOT, "06_RAW_RESULTS")
CORRUPTION_MANIFEST = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "corruption_manifest.csv")

LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]

# Ground-truth MIME types.
FORMAT_EXPECTED_MIMES = {
    "JPEG": ["image/jpeg"],
    "PNG":  ["image/png"],
    "BMP":  ["image/x-ms-bmp", "image/bmp"],
}


def main():
    os.makedirs(RAW_DIR, exist_ok=True)

    # Load corruption manifest for ground truth.
    with open(CORRUPTION_MANIFEST, "r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    # Build lookup: (level, filename) -> format
    gt_lookup = {}
    for row in corr_rows:
        gt_lookup[(row["level"], row["filename"])] = row["format"]

    m_mime = magic.Magic(mime=True)
    m_desc = magic.Magic()  # human-readable description

    results = []
    raw_lines = []

    start = time.time()

    for level in LEVELS:
        level_dir = os.path.join(CORRUPTED_DIR, level)
        files = sorted(os.listdir(level_dir))

        for filename in files:
            filepath = os.path.join(level_dir, filename)
            gt_format = gt_lookup.get((level, filename), "UNKNOWN")

            detected_mime = m_mime.from_file(filepath)
            detected_desc = m_desc.from_file(filepath)

            # Determine if detection is correct.
            expected_mimes = FORMAT_EXPECTED_MIMES.get(gt_format, [])
            detected_correct = detected_mime in expected_mimes

            raw_lines.append(f"{level}/{filename}: {detected_desc} ({detected_mime})")

            results.append({
                "level": level,
                "filename": filename,
                "format": gt_format,
                "detected_mime": detected_mime,
                "detected_description": detected_desc,
                "detected_correct": detected_correct,
            })

    elapsed = time.time() - start

    # Write raw output.
    raw_path = os.path.join(RAW_DIR, "file_command_detection.txt")
    with open(raw_path, "w", encoding="utf-8") as f:
        f.write("\n".join(raw_lines) + "\n")

    # Write CSV.
    csv_path = os.path.join(RAW_DIR, "file_detection.csv")
    fieldnames = ["level", "filename", "format", "detected_mime", "detected_description", "detected_correct"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Summary.
    total = len(results)
    correct = sum(1 for r in results if r["detected_correct"])
    print(f"Detection complete: {total} files tested in {elapsed:.2f}s")
    print(f"Correct detections: {correct}/{total} ({100*correct/total:.1f}%)")
    print()

    for level in LEVELS:
        level_results = [r for r in results if r["level"] == level]
        level_correct = sum(1 for r in level_results if r["detected_correct"])
        print(f"  {level}: {level_correct}/{len(level_results)} correct")

    print()
    for fmt in ["JPEG", "PNG", "BMP"]:
        for level in LEVELS:
            subset = [r for r in results if r["format"] == fmt and r["level"] == level]
            ok = sum(1 for r in subset if r["detected_correct"])
            print(f"  {fmt} {level}: {ok}/{len(subset)}")

    print(f"\nRaw output: {raw_path}")
    print(f"CSV output: {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

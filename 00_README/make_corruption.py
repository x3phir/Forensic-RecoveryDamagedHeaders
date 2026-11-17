#!/usr/bin/env python3
"""
make_corruption.py — P4: Generate 270 corrupted copies.

For each of the 45 source images, creates 6 corrupted copies (L01–L32)
by overwriting the first N bytes with 0x00. Writes corruption_manifest.csv.

Never modifies the source files.
"""

import csv
import hashlib
import os
import shutil
import sys

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
LEVELS = [1, 2, 4, 8, 16, 32]
LEVEL_LABELS = {n: f"L{n:02d}" for n in LEVELS}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

SOURCE_DIR = os.path.join(PROJECT_ROOT, "01_SOURCE")
CORRUPTED_DIR = os.path.join(PROJECT_ROOT, "03_WORKING_COPY")
MANIFEST_IN = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "source_manifest.csv")
MANIFEST_OUT = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "corruption_manifest.csv")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    # Load source manifest.
    with open(MANIFEST_IN, "r", encoding="utf-8") as f:
        sources = list(csv.DictReader(f))

    if len(sources) != 45:
        print(f"FATAL: Expected 45 sources in manifest, found {len(sources)}.")
        return 1

    corruption_rows = []
    total_created = 0

    for src in sources:
        filename = src["filename"]
        src_format = src["format"]
        src_sha = src["sha256"]
        src_path = os.path.join(SOURCE_DIR, filename)

        if not os.path.isfile(src_path):
            print(f"FATAL: Source file missing: {src_path}")
            return 1

        # Verify source hash has not changed.
        actual_sha = sha256_file(src_path)
        if actual_sha != src_sha:
            print(f"FATAL: Source hash mismatch for {filename}!")
            print(f"  Manifest: {src_sha}")
            print(f"  Actual:   {actual_sha}")
            return 1

        # Read original bytes once.
        with open(src_path, "rb") as f:
            original_data = f.read()

        for n in LEVELS:
            label = LEVEL_LABELS[n]
            level_dir = os.path.join(CORRUPTED_DIR, label)
            os.makedirs(level_dir, exist_ok=True)

            out_path = os.path.join(level_dir, filename)

            # Save original bytes that will be overwritten (for repair later).
            original_bytes_hex = original_data[:n].hex()

            # Corrupt: overwrite first N bytes with 0x00.
            corrupted_data = (b'\x00' * n) + original_data[n:]

            with open(out_path, "wb") as f:
                f.write(corrupted_data)

            corrupted_sha = sha256_file(out_path)

            corruption_rows.append({
                "filename": filename,
                "format": src_format,
                "level": label,
                "corruption_bytes": n,
                "offset_start": 0,
                "offset_end": n - 1,
                "original_sha256": src_sha,
                "corrupted_sha256": corrupted_sha,
                "original_bytes_replaced": original_bytes_hex,
            })

            total_created += 1

    # Verify source files are still untouched.
    print("Verifying source integrity post-corruption...")
    for src in sources:
        actual = sha256_file(os.path.join(SOURCE_DIR, src["filename"]))
        if actual != src["sha256"]:
            print(f"FATAL: Source {src['filename']} was modified during corruption!")
            return 1

    # Write corruption manifest.
    fieldnames = [
        "filename", "format", "level", "corruption_bytes",
        "offset_start", "offset_end",
        "original_sha256", "corrupted_sha256", "original_bytes_replaced",
    ]
    with open(MANIFEST_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(corruption_rows)

    print(f"\nCreated {total_created} corrupted files.")
    print(f"Corruption manifest written to {MANIFEST_OUT}")

    # Per-level counts.
    for n in LEVELS:
        label = LEVEL_LABELS[n]
        count = sum(1 for r in corruption_rows if r["level"] == label)
        print(f"  {label}: {count} files")

    # Final check.
    if total_created != 270:
        print(f"WARNING: Expected 270 files, created {total_created}.")
        return 1

    print("\n[OK] Source files verified unchanged after corruption.")
    print("[OK] 270 corrupted files created successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

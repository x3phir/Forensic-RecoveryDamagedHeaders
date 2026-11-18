#!/usr/bin/env python3
"""
validate_corruption.py — P5: Verify corruption happened exactly as intended.

Checks every corrupted file against its manifest entry:
1. First N bytes are all 0x00.
2. Bytes after N match the original source.
3. Corrupted SHA-256 matches manifest.
4. Source files are still unchanged.
"""

import csv
import hashlib
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

SOURCE_DIR = os.path.join(PROJECT_ROOT, "01_SOURCE")
CORRUPTED_DIR = os.path.join(PROJECT_ROOT, "03_WORKING_COPY") if os.path.exists(os.path.join(PROJECT_ROOT, "03_WORKING_COPY")) else os.path.join(PROJECT_ROOT, "03_CORRUPTED")
SOURCE_MANIFEST = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "source_manifest.csv")
CORRUPTION_MANIFEST = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "corruption_manifest.csv")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    errors = []

    # Load manifests.
    with open(SOURCE_MANIFEST, "r", encoding="utf-8") as f:
        src_rows = {r["filename"]: r for r in csv.DictReader(f)}

    with open(CORRUPTION_MANIFEST, "r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    print(f"Corruption manifest: {len(corr_rows)} entries.")

    if len(corr_rows) != 270:
        errors.append(f"Expected 270 entries, found {len(corr_rows)}.")

    # Validate each corrupted file.
    for i, row in enumerate(corr_rows, 1):
        filename = row["filename"]
        level = row["level"]
        n = int(row["corruption_bytes"])
        expected_corr_sha = row["corrupted_sha256"]
        expected_orig_sha = row["original_sha256"]
        expected_orig_bytes = row["original_bytes_replaced"]

        corr_path = os.path.join(CORRUPTED_DIR, level, filename)
        src_path = os.path.join(SOURCE_DIR, filename)

        # File existence.
        if not os.path.isfile(corr_path):
            errors.append(f"[{level}/{filename}] Corrupted file missing.")
            continue

        # Read corrupted file.
        with open(corr_path, "rb") as f:
            corr_data = f.read()

        # Read source file.
        with open(src_path, "rb") as f:
            src_data = f.read()

        # Check 1: First N bytes are all 0x00.
        if corr_data[:n] != b'\x00' * n:
            errors.append(f"[{level}/{filename}] First {n} bytes are not all 0x00.")

        # Check 2: Bytes after N match source.
        if corr_data[n:] != src_data[n:]:
            errors.append(f"[{level}/{filename}] Bytes after offset {n} differ from source.")

        # Check 3: Corrupted SHA-256 matches manifest.
        actual_corr_sha = sha256_file(corr_path)
        if actual_corr_sha != expected_corr_sha:
            errors.append(f"[{level}/{filename}] Corrupted SHA-256 mismatch.")

        # Check 4: Original bytes replaced match manifest.
        actual_orig_bytes = src_data[:n].hex()
        if actual_orig_bytes != expected_orig_bytes:
            errors.append(f"[{level}/{filename}] Original-bytes-replaced mismatch.")

        # Check 5: Original SHA-256 in corruption manifest matches source manifest.
        if expected_orig_sha != src_rows.get(filename, {}).get("sha256", ""):
            errors.append(f"[{level}/{filename}] Original SHA-256 disagrees with source manifest.")

        if i % 45 == 0:
            print(f"  Validated {i}/270 ...")

    # Verify sources unchanged.
    print("\nVerifying source integrity...")
    for fname, src_row in src_rows.items():
        actual = sha256_file(os.path.join(SOURCE_DIR, fname))
        if actual != src_row["sha256"]:
            errors.append(f"[SOURCE] {fname} hash changed!")

    # Summary.
    print("\n" + "=" * 60)
    if errors:
        print(f"VALIDATION FAILED -- {len(errors)} error(s):\n")
        for e in errors:
            print(f"  [FAIL] {e}")
        return 1
    else:
        print("CORRUPTION VALIDATION PASSED -- all 270 files verified.")
        print("  [OK] First N bytes are 0x00 for every corrupted file")
        print("  [OK] Bytes after corruption region match source")
        print("  [OK] Corrupted SHA-256 matches manifest")
        print("  [OK] Original bytes replaced match manifest")
        print("  [OK] Source files unchanged")
        return 0


if __name__ == "__main__":
    sys.exit(main())

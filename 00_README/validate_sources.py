#!/usr/bin/env python3
"""
validate_sources.py — P3: Ground-truth validation of source images.

Verifies:
1. All 45 files in the manifest exist on disk.
2. File type detection via python-magic matches the expected format.
3. Pillow can open and read every image.
4. SHA-256 on disk matches the manifest.
5. First 64 bytes on disk match the manifest.
6. Counts: 15 JPEG, 15 PNG, 15 BMP.
"""

import csv
import hashlib
import os
import shutil
import subprocess
import sys

try:
    import magic
except ImportError:
    magic = None
from PIL import Image

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
SOURCE_DIR = os.path.join(PROJECT_ROOT, "01_SOURCE")
MANIFEST_FILE = os.path.join(PROJECT_ROOT, "02_GROUND_TRUTH", "source_manifest.csv")

# Mapping from manifest format to expected magic MIME types.
FORMAT_TO_MIME = {
    "JPEG": "image/jpeg",
    "PNG":  "image/png",
    "BMP":  "image/x-ms-bmp",  # libmagic may also report image/bmp
}

FORMAT_TO_PILLOW = {
    "JPEG": "JPEG",
    "PNG":  "PNG",
    "BMP":  "BMP",
}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def first_n_bytes_hex(path: str, n: int = 64) -> str:
    with open(path, "rb") as f:
        return f.read(n).hex()


def main():
    errors = []
    warnings = []

    # Load manifest.
    if not os.path.isfile(MANIFEST_FILE):
        print(f"FATAL: Manifest not found: {MANIFEST_FILE}")
        return 1

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"Manifest contains {len(rows)} entries.\n")

    # Check total count.
    if len(rows) != 45:
        errors.append(f"Expected 45 entries in manifest, found {len(rows)}.")

    # Per-format count.
    fmt_counts = {}
    for row in rows:
        fmt_counts[row["format"]] = fmt_counts.get(row["format"], 0) + 1

    for fmt, expected in [("JPEG", 15), ("PNG", 15), ("BMP", 15)]:
        actual = fmt_counts.get(fmt, 0)
        if actual != expected:
            errors.append(f"Expected {expected} {fmt} entries, found {actual}.")

    # File-level checks.
    if magic is not None:
        m = magic.Magic(mime=True)
        detect_mime = lambda p: m.from_file(p)
        print("Using python-magic (libmagic) for MIME detection.")
    else:
        file_exe = shutil.which("file")
        if not file_exe:
            print("FATAL: Neither python-magic nor CLI `file` is available.")
            return 1
        detect_mime = lambda p: subprocess.check_output([file_exe, "--mime-type", "-b", p], text=True).strip()
        print(f"python-magic unavailable; falling back to CLI `file` ({file_exe}).")

    for i, row in enumerate(rows, 1):
        filename = row["filename"]
        fmt = row["format"]
        expected_sha = row["sha256"]
        expected_hex = row["first_64_bytes_hex"]

        filepath = os.path.join(SOURCE_DIR, filename)

        # 1. Existence.
        if not os.path.isfile(filepath):
            errors.append(f"[{filename}] File missing from {SOURCE_DIR}.")
            continue

        # 2. SHA-256.
        actual_sha = sha256_file(filepath)
        if actual_sha != expected_sha:
            errors.append(f"[{filename}] SHA-256 mismatch: manifest={expected_sha[:16]}... actual={actual_sha[:16]}...")

        # 3. First 64 bytes.
        actual_hex = first_n_bytes_hex(filepath, 64)
        if actual_hex != expected_hex:
            errors.append(f"[{filename}] First-64-bytes mismatch.")

        # 4. Magic detection.
        detected_mime = detect_mime(filepath)
        expected_mimes = [FORMAT_TO_MIME.get(fmt, "")]
        # BMP may be reported as image/bmp or image/x-ms-bmp.
        if fmt == "BMP":
            expected_mimes.append("image/bmp")

        if detected_mime not in expected_mimes:
            errors.append(f"[{filename}] Magic detected '{detected_mime}', expected one of {expected_mimes}.")

        # 5. Pillow openability.
        try:
            img = Image.open(filepath)
            img.verify()
            # Re-open to check format (verify() may close the file).
            img2 = Image.open(filepath)
            pil_fmt = img2.format
            expected_pil = FORMAT_TO_PILLOW.get(fmt, "")
            if pil_fmt != expected_pil:
                errors.append(f"[{filename}] Pillow format '{pil_fmt}', expected '{expected_pil}'.")
            img2.close()
        except Exception as e:
            errors.append(f"[{filename}] Pillow failed: {e}")

        status = "OK" if not any(filename in err for err in errors) else "FAIL"
        print(f"  [{i:02d}/45] {filename:20s} SHA={actual_sha[:12]}... magic={detected_mime:20s} {status}")

    # Summary.
    print("\n" + "=" * 60)
    if errors:
        print(f"VALIDATION FAILED -- {len(errors)} error(s):\n")
        for e in errors:
            print(f"  [FAIL] {e}")
        return 1
    else:
        print("VALIDATION PASSED -- all 45 source images verified.")
        print("  [OK] File counts: 15 JPEG, 15 PNG, 15 BMP")
        print("  [OK] SHA-256 hashes match manifest")
        print("  [OK] First 64 bytes match manifest")
        print("  [OK] Magic MIME types correct")
        print("  [OK] Pillow open/verify successful")
        return 0


if __name__ == "__main__":
    sys.exit(main())

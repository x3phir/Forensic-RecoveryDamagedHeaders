#!/usr/bin/env python3
"""
generate_sources.py — P2: Generate 45 deterministic source images.

Creates 15 JPEG, 15 PNG, and 15 BMP synthetic images with deterministic
random seeds, then writes source_manifest.csv to 02_GROUND_TRUTH/.

Each image uses a unique seed derived from its format and index to ensure
reproducibility. Images contain simple colored rectangles so they are
small but structurally valid.
"""

import csv
import hashlib
import os
import random
import sys

from PIL import Image

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FORMATS = {
    "JPEG": {"ext": ".jpg", "count": 15, "pil_format": "JPEG"},
    "PNG":  {"ext": ".png", "count": 15, "pil_format": "PNG"},
    "BMP":  {"ext": ".bmp", "count": 15, "pil_format": "BMP"},
}

# Image dimensions — small enough to be fast, large enough to be realistic.
WIDTH, HEIGHT = 64, 64

# Master seed — all per-image seeds derive from this.
MASTER_SEED = 20261007

# Paths relative to the project root (DF07_NAMA/).
SOURCE_DIR = os.path.join("01_SOURCE")
MANIFEST_DIR = os.path.join("02_GROUND_TRUTH")
MANIFEST_FILE = os.path.join(MANIFEST_DIR, "source_manifest.csv")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def make_seed(fmt_name: str, idx: int) -> int:
    """Deterministic per-image seed across Python processes (SHA-256 based)."""
    digest = hashlib.sha256(f"{fmt_name}:{idx}".encode("utf-8")).digest()
    return MASTER_SEED + (int.from_bytes(digest[:4], "big") % (2**31))


def generate_image(fmt_name: str, idx: int, out_path: str, pil_format: str) -> None:
    """Generate a single deterministic synthetic image."""
    seed = make_seed(fmt_name, idx)
    rng = random.Random(seed)

    img = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = img.load()

    # Fill with a deterministic colour pattern: random rectangles.
    for _ in range(rng.randint(3, 8)):
        r, g, b = rng.randint(0, 255), rng.randint(0, 255), rng.randint(0, 255)
        x0 = rng.randint(0, WIDTH - 1)
        y0 = rng.randint(0, HEIGHT - 1)
        x1 = rng.randint(x0, WIDTH - 1)
        y1 = rng.randint(y0, HEIGHT - 1)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                pixels[x, y] = (r, g, b)

    # JPEG quality fixed for determinism.
    save_kwargs = {}
    if pil_format == "JPEG":
        save_kwargs["quality"] = 85

    img.save(out_path, format=pil_format, **save_kwargs)


def sha256_file(path: str) -> str:
    """Return hex SHA-256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def first_n_bytes_hex(path: str, n: int = 64) -> str:
    """Return the first n bytes of a file as a hex string."""
    with open(path, "rb") as f:
        data = f.read(n)
    return data.hex()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    # Resolve project root: script is in 00_README/, project root is parent.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    source_dir = os.path.join(project_root, SOURCE_DIR)
    manifest_dir = os.path.join(project_root, MANIFEST_DIR)
    manifest_file = os.path.join(project_root, MANIFEST_FILE)

    # Guard against accidental overwrite of locked read-only baseline files.
    existing = [f for f in os.listdir(source_dir) if os.path.isfile(os.path.join(source_dir, f))]
    if existing and "--force" not in sys.argv:
        print(f"ABORT: {source_dir} already contains {len(existing)} baseline file(s). Baseline is immutable (pass --force only in a clean scratch dir).")
        return 1

    manifest_rows = []

    for fmt_name, cfg in FORMATS.items():
        for idx in range(1, cfg["count"] + 1):
            filename = f"{fmt_name}_{idx:02d}{cfg['ext']}"
            filepath = os.path.join(source_dir, filename)

            generate_image(fmt_name, idx, filepath, cfg["pil_format"])

            file_size = os.path.getsize(filepath)
            file_hash = sha256_file(filepath)
            header_hex = first_n_bytes_hex(filepath, 64)

            manifest_rows.append({
                "filename": filename,
                "format": fmt_name,
                "width": WIDTH,
                "height": HEIGHT,
                "size_bytes": file_size,
                "sha256": file_hash,
                "first_64_bytes_hex": header_hex,
            })

            print(f"  Created {filename}  ({file_size} bytes)")

    # Write manifest.
    fieldnames = [
        "filename", "format", "width", "height",
        "size_bytes", "sha256", "first_64_bytes_hex",
    ]
    with open(manifest_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(manifest_rows)

    print(f"\nGenerated {len(manifest_rows)} source images.")
    print(f"Manifest written to {manifest_file}")

    # Summary counts.
    for fmt_name in FORMATS:
        count = sum(1 for r in manifest_rows if r["format"] == fmt_name)
        print(f"  {fmt_name}: {count}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

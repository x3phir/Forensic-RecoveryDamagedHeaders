#!/usr/bin/env python3
"""
build_level_containers.py — Build per-level raw .dd containers (Module Step 4.1).

Concatenates the 45 corrupted files in each level directory (L01..L32) of
03_WORKING_COPY/ with a 4096-byte zero separator between files, writing
04_TOOL_OUTPUT/containers/L01.dd .. L32.dd and 05_RAW_RESULTS/container_sha256.txt.
"""

import csv
import hashlib
import sys
import time
from datetime import datetime
from pathlib import Path

OPERATOR = "Nadhif Arva Anargya"
SEPARATOR = b"\x00" * 4096
LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CORRUPTED_DIR = PROJECT_ROOT / "03_WORKING_COPY"
CONTAINERS_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "containers"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week5_execution.log"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    start_wall = datetime.now()
    t_start = time.perf_counter()

    CONTAINERS_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    sha_lines = []
    built = 0

    for lvl in LEVELS:
        lvl_dir = CORRUPTED_DIR / lvl
        files = sorted(p for p in lvl_dir.iterdir() if p.is_file() and p.suffix.lower() in (".jpg", ".png", ".bmp"))
        if len(files) != 45:
            print(f"FATAL: Expected 45 files in {lvl_dir}, found {len(files)}.")
            return 1

        dd_path = CONTAINERS_DIR / f"{lvl}.dd"
        with dd_path.open("wb") as out_f:
            for p in files:
                out_f.write(p.read_bytes())
                out_f.write(SEPARATOR)

        dd_sha = sha256_file(dd_path)
        sha_lines.append(f"{dd_sha}  04_TOOL_OUTPUT/containers/{lvl}.dd ({dd_path.stat().st_size} bytes)")
        built += 1

    total_dt = time.perf_counter() - t_start
    end_wall = datetime.now()

    sha_txt_path = RAW_DIR / "container_sha256.txt"
    sha_txt_path.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    time_path = RAW_DIR / "container_build_time.txt"
    time_path.write_text(
        f"tool=build_level_containers.py 1.0\n"
        f"start={start_wall.isoformat(timespec='seconds')}\n"
        f"end={end_wall.isoformat(timespec='seconds')}\n"
        f"total_runtime_sec={total_dt:.6f}\n"
        f"containers_built={built}\n",
        encoding="utf-8",
    )

    sha_txt_hash = sha256_file(sha_txt_path)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(
            f"[{end_wall.isoformat(timespec='seconds')}] build_level_containers.py 1.0: "
            f"built={built}/6, runtime={total_dt:.6f}s, container_sha256_txt={sha_txt_hash}\n"
        )

    with COC_FILE.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            end_wall.strftime("%Y-%m-%d %H:%M"),
            "CONT-L01..L32",
            "build_level_dd_containers",
            "04_TOOL_OUTPUT/containers & 05_RAW_RESULTS",
            f"container_sha256.txt SHA256={sha_txt_hash}",
            OPERATOR,
            f"Built 6 level .dd containers (45 files each + 4096B zero separator) in {total_dt:.4f}s",
        ])

    print(f"Built {built} containers in {total_dt:.4f}s")
    print(f"Hashes: {sha_txt_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

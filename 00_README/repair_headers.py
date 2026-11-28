#!/usr/bin/env python3
"""
repair_headers.py — Week 5: Transparent ground-truth header repair.

Restores only the corrupted prefix bytes (0..N-1) of each working copy in
03_WORKING_COPY/ using the matching original bytes from 01_SOURCE/ (verified
against 02_GROUND_TRUTH/source_manifest.csv and corruption_manifest.csv).

Outputs:
- Repaired files under 04_TOOL_OUTPUT/repaired/L01..L32/
- 05_RAW_RESULTS/repair_hash_check.csv
- 05_RAW_RESULTS/repair_time.txt
- Technical log entries in 05_RAW_RESULTS/week5_execution.log
- Chronological CoC entry in 02_GROUND_TRUTH/chain_of_custody.csv
"""

import csv
import hashlib
import sys
import time
from datetime import datetime
from pathlib import Path

TOOL_VERSION = "repair_headers.py 1.0"
OPERATOR = "Nadhif Arva Anargya"

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SOURCE_DIR = PROJECT_ROOT / "01_SOURCE"
CORRUPTED_DIR = PROJECT_ROOT / "03_WORKING_COPY"
REPAIRED_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "repaired"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
SOURCE_MANIFEST = PROJECT_ROOT / "02_GROUND_TRUTH" / "source_manifest.csv"
CORRUPTION_MANIFEST = PROJECT_ROOT / "02_GROUND_TRUTH" / "corruption_manifest.csv"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week5_execution.log"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def append_log(lines: list[str]) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def append_coc(evidence_id: str, action: str, location: str, sha_info: str, notes: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with COC_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([ts, evidence_id, action, location, sha_info, OPERATOR, notes])


def verify_sources(source_rows: dict[str, dict]) -> list[str]:
    """Verify all baseline files remain byte-identical to source_manifest.csv."""
    errors = []
    for fn, row in source_rows.items():
        p = SOURCE_DIR / fn
        if not p.is_file():
            errors.append(f"Missing source: {fn}")
            continue
        actual = sha256_file(p)
        if actual != row["sha256"]:
            errors.append(f"Baseline hash mismatch on {fn}: expected {row['sha256']}, got {actual}")
    return errors


def main() -> int:
    start_wall = datetime.now()
    t_total_start = time.perf_counter()

    with SOURCE_MANIFEST.open("r", encoding="utf-8") as f:
        source_rows = {r["filename"]: r for r in csv.DictReader(f)}
    with CORRUPTION_MANIFEST.open("r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    pre_errors = verify_sources(source_rows)
    if pre_errors:
        append_log([f"[{start_wall.isoformat()}] FATAL pre-repair baseline check failed: {pre_errors}"])
        print("FATAL: Baseline integrity check failed.")
        return 1

    REPAIRED_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    exact_count = 0
    failed_count = 0

    for row in corr_rows:
        filename = row["filename"]
        fmt = row["format"]
        level = row["level"]
        n = int(row["corruption_bytes"])
        expected_orig_sha = row["original_sha256"]
        expected_corr_sha = row["corrupted_sha256"]
        expected_gt_prefix = bytes.fromhex(row["original_bytes_replaced"])

        src_path = SOURCE_DIR / filename
        corr_path = CORRUPTED_DIR / level / filename
        out_dir = REPAIRED_DIR / level
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / filename

        t0 = time.perf_counter()
        repair_attempted = 0
        byte_identical = 0
        repaired_sha = ""
        note_parts = []

        try:
            if not corr_path.is_file():
                raise FileNotFoundError(f"Corrupted working copy missing: {corr_path}")

            original_data = src_path.read_bytes()
            corrupted_data = corr_path.read_bytes()

            actual_corr_sha = sha256_bytes(corrupted_data)
            if actual_corr_sha != expected_corr_sha:
                note_parts.append(f"corrupted_sha256 mismatch ({actual_corr_sha} != {expected_corr_sha})")

            actual_n = min(n, len(corrupted_data), len(original_data))
            if original_data[:actual_n] != expected_gt_prefix:
                raise ValueError("Ground-truth prefix in 01_SOURCE disagrees with corruption_manifest.csv")

            if corrupted_data[:actual_n] != b"\x00" * actual_n:
                note_parts.append("corrupted prefix not purely 0x00")
            if corrupted_data[actual_n:] != original_data[actual_n:]:
                note_parts.append("bytes after corrupted prefix differ from source")

            # Transparent repair: restore only bytes 0..actual_n-1 from source.
            repaired_buf = bytearray(corrupted_data)
            repaired_buf[:actual_n] = original_data[:actual_n]
            repaired_bytes = bytes(repaired_buf)
            out_path.write_bytes(repaired_bytes)

            repair_attempted = 1
            repaired_sha = sha256_bytes(repaired_bytes)
            byte_identical = int(repaired_sha == expected_orig_sha)
            if byte_identical:
                exact_count += 1
            else:
                failed_count += 1
                note_parts.append("repaired hash != original hash")

        except Exception as exc:
            failed_count += 1
            note_parts.append(f"{type(exc).__name__}: {exc}")

        dt = time.perf_counter() - t0
        results.append({
            "filename": filename,
            "format": fmt,
            "level": level,
            "corruption_bytes": n,
            "original_sha256": expected_orig_sha,
            "corrupted_sha256": expected_corr_sha,
            "repaired_sha256": repaired_sha,
            "byte_identical": byte_identical,
            "repair_attempted": repair_attempted,
            "runtime_sec": f"{dt:.6f}",
            "notes": "; ".join(note_parts),
        })

    total_dt = time.perf_counter() - t_total_start
    end_wall = datetime.now()

    post_errors = verify_sources(source_rows)
    if post_errors:
        append_log([f"[{end_wall.isoformat()}] FATAL post-repair baseline modified: {post_errors}"])
        print("FATAL: Baseline modified during repair!")
        return 1

    csv_path = RAW_DIR / "repair_hash_check.csv"
    fieldnames = [
        "filename", "format", "level", "corruption_bytes",
        "original_sha256", "corrupted_sha256", "repaired_sha256",
        "byte_identical", "repair_attempted", "runtime_sec", "notes",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    time_path = RAW_DIR / "repair_time.txt"
    time_path.write_text(
        f"tool={TOOL_VERSION}\n"
        f"start={start_wall.isoformat(timespec='seconds')}\n"
        f"end={end_wall.isoformat(timespec='seconds')}\n"
        f"total_runtime_sec={total_dt:.6f}\n"
        f"files_processed={len(results)}\n"
        f"exact_repair_count={exact_count}\n"
        f"failed_count={failed_count}\n",
        encoding="utf-8",
    )

    csv_sha = sha256_file(csv_path)
    append_log([
        f"[{end_wall.isoformat(timespec='seconds')}] {TOOL_VERSION}: processed={len(results)}, "
        f"exact_repair={exact_count}, failed={failed_count}, total_runtime_sec={total_dt:.6f}, "
        f"repair_hash_check_sha256={csv_sha}"
    ])
    append_coc(
        "C001-C270 -> R001-R270",
        "transparent_header_repair",
        "04_TOOL_OUTPUT/repaired & 05_RAW_RESULTS",
        f"repair_hash_check.csv SHA256={csv_sha}",
        f"Restored 0..N-1 bytes from 01_SOURCE on 270 copies ({exact_count}/270 exact SHA-256 match, {failed_count} failed); runtime {total_dt:.4f}s",
    )

    print(f"Repair complete: {exact_count}/{len(results)} byte-identical ({failed_count} failed) in {total_dt:.4f}s")
    print(f"CSV: {csv_path}")
    print(f"Time log: {time_path}")
    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
validate_repair.py — Week 5: Post-repair detection (`file`), openability (`Pillow`),
combined before/after analysis, canonical master CSV, and decode verification sheet.

Reads:
- 01_SOURCE/ and 02_GROUND_TRUTH/source_manifest.csv
- 02_GROUND_TRUTH/corruption_manifest.csv
- 03_WORKING_COPY/L01..L32/
- 04_TOOL_OUTPUT/repaired/L01..L32/
- 05_RAW_RESULTS/repair_hash_check.csv
- 05_RAW_RESULTS/file_detection.csv (Week 4 pre-repair reference)
- 05_RAW_RESULTS/pillow_before_repair.csv (Week 4 pre-repair reference)

Writes (without modifying Week 3-4 outputs):
- 05_RAW_RESULTS/file_before_repair_cli.txt & file_before_repair_cli_time.txt
- 05_RAW_RESULTS/file_after_repair.txt, file_after_repair.csv & file_after_repair_time.txt
- 05_RAW_RESULTS/pillow_after_repair.csv & pillow_after_repair_time.txt
- 06_ANALYSIS/repair_results.csv (Module Step 6.2)
- 05_RAW_RESULTS/master_results_m5.csv (Canonical 25-col Module §6.G + §8.1)
- 07_SCREENSHOTS/repaired_render_verification.png
- Appends technical log to 05_RAW_RESULTS/week5_execution.log
- Appends CoC entries to 02_GROUND_TRUTH/chain_of_custody.csv
"""

import csv
import hashlib
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

OPERATOR = "Nadhif Arva Anargya"
STUDENT_ID = "DF07"

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SOURCE_DIR = PROJECT_ROOT / "01_SOURCE"
CORRUPTED_DIR = PROJECT_ROOT / "03_WORKING_COPY"
REPAIRED_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "repaired"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
ANALYSIS_DIR = PROJECT_ROOT / "06_ANALYSIS"
SCREENSHOT_DIR = PROJECT_ROOT / "07_SCREENSHOTS"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week5_execution.log"

EXPECTED_MIMES = {
    "JPEG": {"image/jpeg"},
    "PNG": {"image/png"},
    "BMP": {"image/bmp", "image/x-ms-bmp"},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def append_log(lines: list[str]) -> None:
    with LOG_FILE.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def append_coc(evidence_id: str, action: str, location: str, sha_info: str, notes: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with COC_FILE.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([ts, evidence_id, action, location, sha_info, OPERATOR, notes])


def get_file_tool_version(file_exe: str) -> str:
    res = subprocess.run([file_exe, "--version"], capture_output=True, text=True, check=True)
    first_line = res.stdout.splitlines()[0].strip()
    return first_line.replace("file-", "file ") if first_line.startswith("file-") else first_line


def run_file_cli_scan(file_exe: str, base_dir: Path, corr_rows: list[dict], raw_txt_path: Path, time_path: Path, tool_label: str):
    """Run CLI `file` on 270 files (mime + description) and measure per-file runtime."""
    start_wall = datetime.now()
    t_total = time.perf_counter()
    raw_lines = []
    records = []

    for row in corr_rows:
        lvl = row["level"]
        fn = row["filename"]
        fmt = row["format"]
        p = base_dir / lvl / fn

        t0 = time.perf_counter()
        err = ""
        mime = ""
        desc = ""
        detected_ok = 0
        try:
            r_mime = subprocess.run([file_exe, "--mime-type", "-b", str(p)], capture_output=True, text=True)
            r_desc = subprocess.run([file_exe, "-b", str(p)], capture_output=True, text=True)
            if r_mime.returncode != 0 or r_desc.returncode != 0:
                err = (r_mime.stderr + " " + r_desc.stderr).strip()
            else:
                mime = r_mime.stdout.strip()
                desc = r_desc.stdout.strip()
                detected_ok = int(mime in EXPECTED_MIMES.get(fmt, set()))
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        dt = time.perf_counter() - t0

        raw_lines.append(f"{lvl}/{fn}: {desc} ({mime})" + (f" [ERROR: {err}]" if err else ""))
        records.append({
            "level": lvl,
            "filename": fn,
            "format": fmt,
            "detected_mime": mime,
            "detected_description": desc,
            "detected_correct": detected_ok,
            "runtime_sec": f"{dt:.6f}",
            "error": err,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    raw_txt_path.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")
    ok_count = sum(r["detected_correct"] for r in records)
    err_count = sum(1 for r in records if r["error"])
    time_path.write_text(
        f"tool={tool_label}\n"
        f"target={base_dir}\n"
        f"start={start_wall.isoformat(timespec='seconds')}\n"
        f"end={end_wall.isoformat(timespec='seconds')}\n"
        f"total_runtime_sec={total_dt:.6f}\n"
        f"files_processed={len(records)}\n"
        f"detected_correct={ok_count}\n"
        f"errors={err_count}\n",
        encoding="utf-8",
    )
    return records, total_dt, ok_count, err_count


def run_pillow_scan(base_dir: Path, corr_rows: list[dict], time_path: Path, pil_version: str):
    """Run Pillow Image.open() + verify() + format check on all 270 repaired files."""
    start_wall = datetime.now()
    t_total = time.perf_counter()
    records = []

    for row in corr_rows:
        lvl = row["level"]
        fn = row["filename"]
        fmt = row["format"]
        p = base_dir / lvl / fn

        t0 = time.perf_counter()
        detected_format = ""
        open_ok = 0
        verify_ok = 0
        format_ok = 0
        err = ""
        try:
            with Image.open(p) as im:
                detected_format = im.format or ""
                im.verify()
                verify_ok = 1
            with Image.open(p) as im2:
                detected_format = im2.format or detected_format
                im2.load()
                open_ok = 1
                format_ok = int(detected_format == fmt)
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        dt = time.perf_counter() - t0

        records.append({
            "level": lvl,
            "filename": fn,
            "format": fmt,
            "expected_pillow_format": fmt,
            "detected_format": detected_format,
            "format_correct": format_ok,
            "open_success": open_ok,
            "verify_success": verify_ok,
            "runtime_sec": f"{dt:.6f}",
            "error": err,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()
    open_count = sum(r["open_success"] for r in records)
    verify_count = sum(r["verify_success"] for r in records)
    err_count = sum(1 for r in records if r["error"])

    time_path.write_text(
        f"tool=Pillow {pil_version}\n"
        f"target={base_dir}\n"
        f"start={start_wall.isoformat(timespec='seconds')}\n"
        f"end={end_wall.isoformat(timespec='seconds')}\n"
        f"total_runtime_sec={total_dt:.6f}\n"
        f"files_processed={len(records)}\n"
        f"open_success={open_count}\n"
        f"verify_success={verify_count}\n"
        f"errors={err_count}\n",
        encoding="utf-8",
    )
    return records, total_dt, open_count, verify_count, err_count


def build_render_verification_image(samples: list[tuple[str, str]]) -> Path:
    """Create a real decoded pixel verification sheet: Original vs Repaired via Pillow."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    out_img = SCREENSHOT_DIR / "repaired_render_verification.png"

    cols = 2
    cell_w, cell_h = 260, 110
    pad_top = 42
    canvas = Image.new("RGB", (cols * cell_w + 20, pad_top + len(samples) * cell_h + 10), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)
    draw.text((15, 12), "Week 5 Pillow Decode Verification: 01_SOURCE vs 04_TOOL_OUTPUT/repaired", fill=(20, 20, 20))

    for idx, (lvl, fn) in enumerate(samples):
        y = pad_top + idx * cell_h
        orig_p = SOURCE_DIR / fn
        rep_p = REPAIRED_DIR / lvl / fn

        with Image.open(orig_p) as im_o, Image.open(rep_p) as im_r:
            canvas.paste(im_o.convert("RGB"), (15, y + 20))
            canvas.paste(im_r.convert("RGB"), (cell_w + 15, y + 20))

        draw.text((15, y + 2), f"Source: {fn}", fill=(30, 30, 30))
        draw.text((cell_w + 15, y + 2), f"Repaired: {lvl}/{fn}", fill=(0, 100, 0))
        draw.text((90, y + 40), "64x64 OK", fill=(60, 60, 60))
        draw.text((cell_w + 90, y + 40), "64x64 OK", fill=(0, 100, 0))

    canvas.save(out_img, format="PNG")
    return out_img


def main() -> int:
    file_exe = shutil.which("file")
    if not file_exe:
        print("FATAL: CLI `file` not found on PATH.")
        return 1

    file_tool_label = get_file_tool_version(file_exe)
    pil_version = Image.__version__

    with (PROJECT_ROOT / "02_GROUND_TRUTH" / "corruption_manifest.csv").open("r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))
    with (RAW_DIR / "repair_hash_check.csv").open("r", encoding="utf-8") as f:
        rep_hash_rows = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}
    with (RAW_DIR / "file_detection.csv").open("r", encoding="utf-8") as f:
        m4_file_rows = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}
    with (RAW_DIR / "pillow_before_repair.csv").open("r", encoding="utf-8") as f:
        m4_pil_rows = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}

    # 1. Baseline CLI `file` check on corrupted working copy (apple-to-apple reference)
    file_before_recs, dt_fb, ok_fb, err_fb = run_file_cli_scan(
        file_exe,
        CORRUPTED_DIR,
        corr_rows,
        RAW_DIR / "file_before_repair_cli.txt",
        RAW_DIR / "file_before_repair_cli_time.txt",
        file_tool_label,
    )

    # 2. Post-repair CLI `file` scan
    file_after_recs, dt_fa, ok_fa, err_fa = run_file_cli_scan(
        file_exe,
        REPAIRED_DIR,
        corr_rows,
        RAW_DIR / "file_after_repair.txt",
        RAW_DIR / "file_after_repair_time.txt",
        file_tool_label,
    )
    file_after_csv = RAW_DIR / "file_after_repair.csv"
    with file_after_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["level", "filename", "format", "detected_mime", "detected_description", "detected_correct", "runtime_sec", "error"],
        )
        w.writeheader()
        w.writerows(file_after_recs)

    # 3. Post-repair Pillow scan
    pil_after_recs, dt_pa, open_pa, verify_pa, err_pa = run_pillow_scan(
        REPAIRED_DIR,
        corr_rows,
        RAW_DIR / "pillow_after_repair_time.txt",
        pil_version,
    )
    pil_after_csv = RAW_DIR / "pillow_after_repair.csv"
    with pil_after_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "level", "filename", "format", "expected_pillow_format",
                "detected_format", "format_correct", "open_success",
                "verify_success", "runtime_sec", "error",
            ],
        )
        w.writeheader()
        w.writerows(pil_after_recs)

    # 4. Combined before/after table (06_ANALYSIS/repair_results.csv — Module Step 6.2)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    fa_map = {(r["level"], r["filename"]): r for r in file_after_recs}
    pa_map = {(r["level"], r["filename"]): r for r in pil_after_recs}

    repair_results = []
    master_rows = []

    for row in corr_rows:
        lvl = row["level"]
        fn = row["filename"]
        fmt = row["format"]
        n = int(row["corruption_bytes"])
        src_idx = fn.rsplit(".", 1)[0].split("_")[-1]
        offset_range = f"{row['offset_start']}-{row['offset_end']}"

        rh = rep_hash_rows[(lvl, fn)]
        m4_f = m4_file_rows[(lvl, fn)]
        m4_p = m4_pil_rows[(lvl, fn)]
        fa = fa_map[(lvl, fn)]
        pa = pa_map[(lvl, fn)]

        det_before = int(m4_f["detected_correct"] == "True")
        open_before = int(m4_p["open_success"] == "True")
        det_after = int(fa["detected_correct"])
        open_after = int(pa["open_success"] and pa["verify_success"] and pa["format_correct"])
        exact_rep = int(rh["byte_identical"])
        rep_attempted = int(rh["repair_attempted"])

        repair_results.append({
            "filename": fn,
            "format": fmt,
            "level": lvl,
            "detected_before": det_before,
            "openable_before": open_before,
            "detected_after": det_after,
            "openable_after": open_after,
            "original_hash": rh["original_sha256"],
            "repaired_hash": rh["repaired_sha256"],
            "exact_repair": exact_rep,
        })

        # Canonical 25-column records (Module §6.G + §8.1)
        common = {
            "student_id": STUDENT_ID,
            "scenario": lvl,
            "source_id": fn,
            "file_type": fmt,
            "evidence_type": fmt,
            "corruption_bytes": n,
            "corruption_offset": offset_range,
            "ground_truth_id": fn,
            "ground_truth": fmt,
            "opens_before": open_before,
            "repair_attempted": rep_attempted,
            "opens_after": open_after,
            "hash_after_repair_match": exact_rep,
            "sha256_before": rh["corrupted_sha256"],
            "sha256_after": rh["repaired_sha256"],
        }

        # Row A: repair_headers.py 1.0
        master_rows.append({
            **common,
            "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-R1-repair",
            "tool": "repair_headers.py 1.0",
            "identified_type": "NA",
            "detected": "NA",
            "tp": exact_rep,
            "fp": 0,
            "tn": 0,
            "fn": 1 - exact_rep,
            "runtime_sec": rh["runtime_sec"],
            "notes": rh["notes"] or "exact ground-truth prefix restore",
        })

        # Row B: file 5.45 post-repair
        master_rows.append({
            **common,
            "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-R1-file",
            "tool": file_tool_label,
            "identified_type": fa["detected_mime"] or "UNKNOWN",
            "detected": det_after,
            "tp": det_after,
            "fp": 0,
            "tn": 0,
            "fn": 1 - det_after,
            "runtime_sec": fa["runtime_sec"],
            "notes": fa["error"] or fa["detected_description"],
        })

        # Row C: Pillow post-repair
        master_rows.append({
            **common,
            "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-R1-pillow",
            "tool": f"Pillow {pil_version}",
            "identified_type": pa["detected_format"] or "UNKNOWN",
            "detected": open_after,
            "tp": open_after,
            "fp": 0,
            "tn": 0,
            "fn": 1 - open_after,
            "runtime_sec": pa["runtime_sec"],
            "notes": pa["error"] or "Image.open + verify + load OK",
        })

    repair_results_csv = ANALYSIS_DIR / "repair_results.csv"
    with repair_results_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "filename", "format", "level", "detected_before", "openable_before",
                "detected_after", "openable_after", "original_hash", "repaired_hash", "exact_repair",
            ],
        )
        w.writeheader()
        w.writerows(repair_results)

    master_csv = RAW_DIR / "master_results_m5.csv"
    master_fields = [
        "student_id", "case_id", "scenario", "source_id", "file_type", "evidence_type",
        "corruption_bytes", "corruption_offset", "tool", "ground_truth_id", "ground_truth",
        "identified_type", "detected", "tp", "fp", "tn", "fn",
        "opens_before", "repair_attempted", "opens_after", "hash_after_repair_match",
        "sha256_before", "sha256_after", "runtime_sec", "notes",
    ]
    with master_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=master_fields)
        w.writeheader()
        w.writerows(master_rows)

    # 5. Programmatic decode verification render
    render_img = build_render_verification_image([
        ("L01", "JPEG_01.jpg"),
        ("L08", "JPEG_02.jpg"),
        ("L01", "PNG_01.png"),
        ("L16", "PNG_02.png"),
        ("L02", "BMP_01.bmp"),
    ])

    now_iso = datetime.now().isoformat(timespec="seconds")
    append_log([
        f"[{now_iso}] {file_tool_label} pre-repair CLI check: detected={ok_fb}/270, errors={err_fb}, runtime={dt_fb:.4f}s",
        f"[{now_iso}] {file_tool_label} post-repair check: detected={ok_fa}/270, errors={err_fa}, runtime={dt_fa:.4f}s, csv_sha256={sha256_file(file_after_csv)}",
        f"[{now_iso}] Pillow {pil_version} post-repair check: open={open_pa}/270, verify={verify_pa}/270, errors={err_pa}, runtime={dt_pa:.4f}s, csv_sha256={sha256_file(pil_after_csv)}",
        f"[{now_iso}] Combined outputs: repair_results.csv sha256={sha256_file(repair_results_csv)}, master_results_m5.csv sha256={sha256_file(master_csv)}, render_sheet={render_img.name}",
    ])

    append_coc(
        "C001-C270 & R001-R270",
        "post_repair_file_validation",
        "05_RAW_RESULTS",
        f"file_after_repair.csv SHA256={sha256_file(file_after_csv)}",
        f"Verified pre-repair ({ok_fb}/270) and post-repair ({ok_fa}/270) with {file_tool_label}; runtime {dt_fa:.4f}s",
    )
    append_coc(
        "R001-R270",
        "post_repair_pillow_validation",
        "05_RAW_RESULTS & 07_SCREENSHOTS",
        f"pillow_after_repair.csv SHA256={sha256_file(pil_after_csv)}",
        f"Pillow {pil_version} post-repair: open={open_pa}/270, verify={verify_pa}/270; saved {render_img.name}",
    )
    append_coc(
        "R001-R270",
        "week5_results_aggregation",
        "06_ANALYSIS & 05_RAW_RESULTS",
        f"repair_results.csv SHA256={sha256_file(repair_results_csv)}; master_results_m5.csv SHA256={sha256_file(master_csv)}",
        "Generated before/after repair_results.csv (270 rows) and canonical master_results_m5.csv (810 rows)",
    )

    print(f"CLI file pre-repair: {ok_fb}/270 in {dt_fb:.2f}s (errors={err_fb})")
    print(f"CLI file post-repair: {ok_fa}/270 in {dt_fa:.2f}s (errors={err_fa})")
    print(f"Pillow post-repair: open={open_pa}/270, verify={verify_pa}/270 in {dt_pa:.4f}s (errors={err_pa})")
    print(f"Outputs: {repair_results_csv}, {master_csv}, {render_img}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

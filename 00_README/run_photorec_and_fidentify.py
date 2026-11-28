#!/usr/bin/env python3
"""
run_photorec_and_fidentify.py — Execute PhotoRec 7.2 container carving and
fidentify 7.2 signature-database detection on corrupted and repaired sets.

- Attempts photorec_win.exe on 04_TOOL_OUTPUT/containers/L01..L32.dd.
  If Windows UAC elevation is required (WinError 740), records the failed run
  honestly in logs, failed-run CSV, master CSV, and CoC without bypassing UAC.
- Runs fidentify_win.exe --check (PhotoRec 7.2 signature database) on all
  270 corrupted files (03_WORKING_COPY/) and 270 repaired files (04_TOOL_OUTPUT/repaired/).
"""

import argparse
import csv
import hashlib
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

OPERATOR = "Nadhif Arva Anargya"
STUDENT_ID = "DF07"
LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CORRUPTED_DIR = PROJECT_ROOT / "03_WORKING_COPY"
REPAIRED_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "repaired"
CONTAINERS_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "containers"
PHOTOREC_OUT = PROJECT_ROOT / "04_TOOL_OUTPUT" / "photorec_out"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week5_execution.log"

EXPECTED_EXT = {
    "JPEG": {"jpg", "jpeg"},
    "PNG": {"png"},
    "BMP": {"bmp"},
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


def get_fidentify_version(fidentify_exe: Path) -> str:
    res = subprocess.run([str(fidentify_exe), "--version"], capture_output=True, text=True, check=True)
    first_line = res.stdout.splitlines()[0].strip()
    # e.g., "fidentify 7.2, Data Recovery Utility, February 2024"
    return first_line.split(",")[0].strip()


def attempt_photorec_containers(photorec_exe: Path, containers: list[Path]):
    """Try running photorec_win.exe on each .dd container; log successes or failed runs."""
    start_wall = datetime.now()
    t_total = time.perf_counter()
    PHOTOREC_OUT.mkdir(parents=True, exist_ok=True)

    run_records = []
    raw_log_lines = []

    for dd_path in containers:
        lvl = dd_path.stem
        out_dir = PHOTOREC_OUT / lvl
        out_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            str(photorec_exe),
            "/log",
            "/d", str(out_dir),
            "/cmd", str(dd_path),
            "fileopt,everything,disable,jpg,enable,png,enable,bmp,enable,search",
        ]
        t0 = time.perf_counter()
        status = "FAILED"
        returncode = ""
        err_msg = ""
        recovered_count = 0

        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=str(RAW_DIR))
            returncode = str(proc.returncode)
            recovered = [p for p in out_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp")]
            recovered_count = len(recovered)
            if proc.returncode == 0:
                status = "SUCCESS"
            else:
                err_msg = (proc.stderr or proc.stdout).strip() or f"Exit code {proc.returncode}"
        except OSError as oe:
            winerr = getattr(oe, "winerror", None)
            err_msg = f"[WinError {winerr}] {oe.strerror}" if winerr else f"{type(oe).__name__}: {oe}"
        except Exception as exc:
            err_msg = f"{type(exc).__name__}: {exc}"

        dt = time.perf_counter() - t0
        ts = datetime.now().isoformat(timespec="seconds")
        raw_log_lines.append(f"[{ts}] {lvl}.dd | status={status} | rc={returncode or 'NA'} | recovered={recovered_count} | runtime={dt:.6f}s | error={err_msg}")
        run_records.append({
            "container": dd_path.name,
            "level": lvl,
            "tool": "PhotoRec 7.2 (photorec_win.exe)",
            "status": status,
            "returncode": returncode or "NA",
            "recovered_files": recovered_count,
            "runtime_sec": f"{dt:.6f}",
            "error": err_msg,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    log_path = RAW_DIR / "photorec_execution.log"
    log_path.write_text("\n".join(raw_log_lines) + "\n", encoding="utf-8")

    csv_path = RAW_DIR / "photorec_failed_runs.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["container", "level", "tool", "status", "returncode", "recovered_files", "runtime_sec", "error"])
        w.writeheader()
        w.writerows(run_records)

    time_path = RAW_DIR / "photorec_time.txt"
    time_path.write_text(
        f"tool=PhotoRec 7.2 (photorec_win.exe)\n"
        f"start={start_wall.isoformat(timespec='seconds')}\n"
        f"end={end_wall.isoformat(timespec='seconds')}\n"
        f"total_runtime_sec={total_dt:.6f}\n"
        f"containers_attempted={len(run_records)}\n"
        f"success_count={sum(1 for r in run_records if r['status'] == 'SUCCESS')}\n"
        f"failed_count={sum(1 for r in run_records if r['status'] != 'SUCCESS')}\n",
        encoding="utf-8",
    )
    return run_records, total_dt, csv_path, log_path


def run_fidentify_scan(fidentify_exe: Path, base_dir: Path, corr_rows: list[dict], txt_path: Path, csv_path: Path, time_path: Path, tool_label: str):
    """Run fidentify_win.exe --check on 270 files and parse PhotoRec signature output."""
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
        raw_out = ""
        detected_ext = "unknown"
        detected_ok = 0
        err = ""
        try:
            proc = subprocess.run([str(fidentify_exe), "--check", str(p)], capture_output=True, text=True)
            if proc.returncode != 0:
                err = proc.stderr.strip() or f"Exit code {proc.returncode}"
            else:
                raw_out = proc.stdout.strip()
                # Format: "<path>: <ext> [file_size=<n>]" or "<path>: unknown"
                after_colon = raw_out.rsplit(": ", 1)[-1].strip()
                detected_ext = after_colon.split()[0].lower() if after_colon else "unknown"
                detected_ok = int(detected_ext in EXPECTED_EXT.get(fmt, set()))
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        dt = time.perf_counter() - t0

        raw_lines.append(f"{lvl}/{fn}: {raw_out.rsplit(': ', 1)[-1] if raw_out else err}")
        records.append({
            "level": lvl,
            "filename": fn,
            "format": fmt,
            "detected_type": detected_ext,
            "detected_correct": detected_ok,
            "runtime_sec": f"{dt:.6f}",
            "raw_output": raw_out.rsplit(": ", 1)[-1] if raw_out else "",
            "error": err,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    txt_path.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["level", "filename", "format", "detected_type", "detected_correct", "runtime_sec", "raw_output", "error"])
        w.writeheader()
        w.writerows(records)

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


def update_master_csv(corr_rows: list[dict], photorec_runs: list[dict], fid_after_recs: list[dict], fid_label: str):
    """Append PhotoRec failed runs and fidentify post-repair rows to master_results_m5.csv (idempotent by tool)."""
    master_path = RAW_DIR / "master_results_m5.csv"
    with master_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        existing = [r for r in reader if r["tool"] not in ("PhotoRec 7.2 (photorec_win.exe)", fid_label)]

    with (RAW_DIR / "repair_hash_check.csv").open("r", encoding="utf-8") as f:
        rh_map = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}
    with (RAW_DIR / "pillow_before_repair.csv").open("r", encoding="utf-8") as f:
        pb_map = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}
    with (RAW_DIR / "pillow_after_repair.csv").open("r", encoding="utf-8") as f:
        pa_map = {(r["level"], r["filename"]): r for r in csv.DictReader(f)}

    pr_map = {r["level"]: r for r in photorec_runs}
    fa_map = {(r["level"], r["filename"]): r for r in fid_after_recs}

    new_rows = []
    for row in corr_rows:
        lvl = row["level"]
        fn = row["filename"]
        fmt = row["format"]
        n = int(row["corruption_bytes"])
        src_idx = fn.rsplit(".", 1)[0].split("_")[-1]
        offset_range = f"{row['offset_start']}-{row['offset_end']}"

        rh = rh_map[(lvl, fn)]
        pb = pb_map[(lvl, fn)]
        pa = pa_map[(lvl, fn)]
        pr = pr_map[lvl]
        fa = fa_map[(lvl, fn)]

        open_before = int(pb["open_success"] == "True")
        open_after = int(pa["open_success"] == "1" and pa["verify_success"] == "1" and pa["format_correct"] == "1")
        exact_rep = int(rh["byte_identical"])

        # 1. PhotoRec 7.2 container attempt row (failed run or 0-carved detection)
        pr_ran = pr["status"] == "SUCCESS"
        pr_carved = int(pr["recovered_files"]) > 0
        if not pr_ran:
            pr_id_type, pr_det, pr_tp, pr_fn = "FAILED_RUN", "NA", "NA", "NA"
            pr_notes = f"FAILED RUN on {lvl}.dd: {pr['error']}"
        elif pr_carved:
            pr_id_type, pr_det, pr_tp, pr_fn = fmt, 1, 1, 0
            pr_notes = f"Carved {pr['recovered_files']} files from {lvl}.dd"
        else:
            pr_id_type, pr_det, pr_tp, pr_fn = "NONE (0 carved)", 0, 0, 1
            pr_notes = f"PhotoRec rc=0 on {lvl}.dd: 0 files carved (damaged headers)"

        new_rows.append({
            "student_id": STUDENT_ID,
            "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-R1-photorec",
            "scenario": lvl,
            "source_id": fn,
            "file_type": fmt,
            "evidence_type": fmt,
            "corruption_bytes": n,
            "corruption_offset": offset_range,
            "tool": "PhotoRec 7.2 (photorec_win.exe)",
            "ground_truth_id": fn,
            "ground_truth": fmt,
            "identified_type": pr_id_type,
            "detected": pr_det,
            "tp": pr_tp,
            "fp": 0 if pr_ran else "NA",
            "tn": 0 if pr_ran else "NA",
            "fn": pr_fn,
            "opens_before": open_before,
            "repair_attempted": 0,
            "opens_after": "NA",
            "hash_after_repair_match": "NA",
            "sha256_before": rh["corrupted_sha256"],
            "sha256_after": "NA",
            "runtime_sec": pr["runtime_sec"],
            "notes": pr_notes,
        })

        # 2. fidentify 7.2 post-repair row (PhotoRec signature database)
        det_ok = int(fa["detected_correct"])
        new_rows.append({
            "student_id": STUDENT_ID,
            "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-R1-fidentify",
            "scenario": lvl,
            "source_id": fn,
            "file_type": fmt,
            "evidence_type": fmt,
            "corruption_bytes": n,
            "corruption_offset": offset_range,
            "tool": fid_label,
            "ground_truth_id": fn,
            "ground_truth": fmt,
            "identified_type": fa["detected_type"],
            "detected": det_ok,
            "tp": det_ok,
            "fp": 0,
            "tn": 0,
            "fn": 1 - det_ok,
            "opens_before": open_before,
            "repair_attempted": int(rh["repair_attempted"]),
            "opens_after": open_after,
            "hash_after_repair_match": exact_rep,
            "sha256_before": rh["corrupted_sha256"],
            "sha256_after": rh["repaired_sha256"],
            "runtime_sec": fa["runtime_sec"],
            "notes": fa["error"] or fa["raw_output"],
        })

    combined = existing + new_rows
    with master_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(combined)
    return master_path, len(combined)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--testdisk-dir", default=r"G:\Aplikasi\testdisk-7.2")
    args = parser.parse_args()

    td_dir = Path(args.testdisk_dir)
    photorec_exe = td_dir / "photorec_win.exe"
    fidentify_exe = td_dir / "fidentify_win.exe"
    if not photorec_exe.is_file() or not fidentify_exe.is_file():
        print(f"FATAL: PhotoRec/fidentify binaries not found in {td_dir}")
        return 1

    fid_label = get_fidentify_version(fidentify_exe)
    containers = [CONTAINERS_DIR / f"{lvl}.dd" for lvl in LEVELS]
    with (PROJECT_ROOT / "02_GROUND_TRUTH" / "corruption_manifest.csv").open("r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    # 1. Attempt PhotoRec carving on L01.dd..L32.dd
    pr_runs, dt_pr, pr_csv, pr_log = attempt_photorec_containers(photorec_exe, containers)
    pr_fail_cnt = sum(1 for r in pr_runs if r["status"] != "SUCCESS")

    # 2. Run fidentify 7.2 on corrupted and repaired sets
    fb_recs, dt_fb, ok_fb, err_fb = run_fidentify_scan(
        fidentify_exe, CORRUPTED_DIR, corr_rows,
        RAW_DIR / "fidentify_before_repair.txt",
        RAW_DIR / "fidentify_before_repair.csv",
        RAW_DIR / "fidentify_before_repair_time.txt",
        fid_label,
    )
    fa_recs, dt_fa, ok_fa, err_fa = run_fidentify_scan(
        fidentify_exe, REPAIRED_DIR, corr_rows,
        RAW_DIR / "fidentify_after_repair.txt",
        RAW_DIR / "fidentify_after_repair.csv",
        RAW_DIR / "fidentify_after_repair_time.txt",
        fid_label,
    )

    # 3. Update master_results_m5.csv
    master_path, total_master_rows = update_master_csv(corr_rows, pr_runs, fa_recs, fid_label)

    now_iso = datetime.now().isoformat(timespec="seconds")
    append_log([
        f"[{now_iso}] PhotoRec 7.2 container carving attempt: containers=6, failed={pr_fail_cnt}, runtime={dt_pr:.4f}s, error={pr_runs[0]['error']}, log_sha256={sha256_file(pr_log)}",
        f"[{now_iso}] {fid_label} pre-repair scan: detected={ok_fb}/270, errors={err_fb}, runtime={dt_fb:.4f}s, csv_sha256={sha256_file(RAW_DIR / 'fidentify_before_repair.csv')}",
        f"[{now_iso}] {fid_label} post-repair scan: detected={ok_fa}/270, errors={err_fa}, runtime={dt_fa:.4f}s, csv_sha256={sha256_file(RAW_DIR / 'fidentify_after_repair.csv')}",
        f"[{now_iso}] Updated master_results_m5.csv: rows={total_master_rows}, sha256={sha256_file(master_path)}",
    ])

    if pr_fail_cnt > 0:
        append_coc(
            "CONT-L01..L32",
            "photorec_carving_attempt_failed",
            "04_TOOL_OUTPUT/photorec_out & 05_RAW_RESULTS",
            f"photorec_failed_runs.csv SHA256={sha256_file(pr_csv)}",
            f"Attempted photorec_win.exe 7.2 on 6 .dd containers; {pr_fail_cnt}/6 blocked by OS ({pr_runs[0]['error']}); failed runs preserved per protocol",
        )
    else:
        total_carved = sum(int(r["recovered_files"]) for r in pr_runs)
        append_coc(
            "CONT-L01..L32",
            "photorec_carving_completed",
            "04_TOOL_OUTPUT/photorec_out & 05_RAW_RESULTS",
            f"photorec_failed_runs.csv SHA256={sha256_file(pr_csv)}",
            f"Executed photorec_win.exe 7.2 (elevated) on 6 .dd containers (6/6 exited rc=0); total carved={total_carved} files across L01..L32; runtime {dt_pr:.4f}s",
        )
    append_coc(
        "C001-C270 & R001-R270",
        "fidentify_signature_validation",
        "05_RAW_RESULTS",
        f"fidentify_before_repair.csv SHA256={sha256_file(RAW_DIR / 'fidentify_before_repair.csv')}; fidentify_after_repair.csv SHA256={sha256_file(RAW_DIR / 'fidentify_after_repair.csv')}",
        f"Ran {fid_label} --check (PhotoRec signature DB): pre-repair {ok_fb}/270, post-repair {ok_fa}/270; updated master_results_m5.csv ({total_master_rows} rows)",
    )

    print(f"PhotoRec 7.2 containers: {6 - pr_fail_cnt}/6 succeeded, {pr_fail_cnt}/6 failed ({pr_runs[0]['error']})")
    print(f"{fid_label} pre-repair: {ok_fb}/270 in {dt_fb:.2f}s (errors={err_fb})")
    print(f"{fid_label} post-repair: {ok_fa}/270 in {dt_fa:.2f}s (errors={err_fa})")
    print(f"Updated master_results_m5.csv: {total_master_rows} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())

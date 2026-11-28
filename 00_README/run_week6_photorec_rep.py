#!/usr/bin/env python3
"""
run_week6_photorec_rep.py — Week 6: 3x PhotoRec 7.2 replications (R1, R2, R3)
on 04_TOOL_OUTPUT/containers/L01..L32.dd plus 1 cross-validation pass on
04_TOOL_OUTPUT/containers_repaired/L01_repaired..L32_repaired.dd.

Run from an Administrator PowerShell (UAC elevation required by photorec_win.exe).
"""

import argparse
import csv
import hashlib
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import Image

OPERATOR = "Nadhif Arva Anargya"
LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]
REPS = ["R1", "R2", "R3"]

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
CORRUPT_CONTAINERS = PROJECT_ROOT / "04_TOOL_OUTPUT" / "containers"
REPAIRED_CONTAINERS = PROJECT_ROOT / "04_TOOL_OUTPUT" / "containers_repaired"
PHOTOREC_REP_OUT = PROJECT_ROOT / "04_TOOL_OUTPUT" / "photorec_rep"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
W6_DIR = RAW_DIR / "week6"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week6_execution.log"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def run_photorec_container(photorec_exe: Path, dd_path: Path, out_dir: Path, log_cwd: Path):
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
    rc = "NA"
    err = ""
    carved_imgs = []
    openable = 0

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=str(log_cwd))
        rc = str(proc.returncode)
        # PhotoRec creates <out_dir>.1, <out_dir>.2, ... if <out_dir> already exists
        search_dirs = [p for p in out_dir.parent.iterdir() if p.is_dir() and (p.name == out_dir.name or p.name.startswith(out_dir.name + "."))]
        for sd in search_dirs:
            for f in sd.rglob("*"):
                if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp"):
                    carved_imgs.append(f)
        for p in carved_imgs:
            try:
                with Image.open(p) as im:
                    im.verify()
                openable += 1
            except Exception:
                pass
        status = "SUCCESS" if proc.returncode == 0 else "FAILED"
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout).strip() or f"Exit code {proc.returncode}"
    except OSError as oe:
        winerr = getattr(oe, "winerror", None)
        err = f"[WinError {winerr}] {oe.strerror}" if winerr else f"{type(oe).__name__}: {oe}"
    except Exception as exc:
        err = f"{type(exc).__name__}: {exc}"

    dt = time.perf_counter() - t0
    return status, rc, len(carved_imgs), openable, dt, err


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--testdisk-dir", default=r"G:\Aplikasi\testdisk-7.2")
    args = parser.parse_args()

    photorec_exe = Path(args.testdisk_dir) / "photorec_win.exe"
    if not photorec_exe.is_file():
        print(f"FATAL: {photorec_exe} not found.")
        return 1

    W6_DIR.mkdir(parents=True, exist_ok=True)
    pr_log_dir = W6_DIR / "photorec_logs"
    pr_log_dir.mkdir(parents=True, exist_ok=True)

    rep_rows = []
    for rep in REPS:
        for lvl in LEVELS:
            dd = CORRUPT_CONTAINERS / f"{lvl}.dd"
            out_dir = PHOTOREC_REP_OUT / rep / "corrupted" / lvl
            status, rc, carved, openable, dt, err = run_photorec_container(photorec_exe, dd, out_dir, pr_log_dir)
            rep_rows.append({
                "rep": rep, "condition": "corrupted", "level": lvl, "container": dd.name,
                "status": status, "returncode": rc, "carved_files": carved,
                "openable_carved": openable, "runtime_sec": f"{dt:.6f}", "error": err,
            })

    repaired_rows = []
    for lvl in LEVELS:
        dd = REPAIRED_CONTAINERS / f"{lvl}_repaired.dd"
        out_dir = PHOTOREC_REP_OUT / "cross_val_repaired" / lvl
        status, rc, carved, openable, dt, err = run_photorec_container(photorec_exe, dd, out_dir, pr_log_dir)
        repaired_rows.append({
            "rep": "CV_REPAIRED", "condition": "repaired", "level": lvl, "container": dd.name,
            "status": status, "returncode": rc, "carved_files": carved,
            "openable_carved": openable, "runtime_sec": f"{dt:.6f}", "error": err,
        })

    rep_csv = W6_DIR / "photorec_rep_runs.csv"
    with rep_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rep_rows[0].keys()))
        w.writeheader()
        w.writerows(rep_rows)

    cv_csv = W6_DIR / "photorec_repaired_check.csv"
    with cv_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(repaired_rows[0].keys()))
        w.writeheader()
        w.writerows(repaired_rows)

    now = datetime.now()
    succ_cor = sum(1 for r in rep_rows if r["status"] == "SUCCESS")
    carved_cor = sum(r["carved_files"] for r in rep_rows)
    succ_cv = sum(1 for r in repaired_rows if r["status"] == "SUCCESS")
    carved_cv = sum(r["carved_files"] for r in repaired_rows)
    open_cv = sum(r["openable_carved"] for r in repaired_rows)

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(
            f"[{now.isoformat(timespec='seconds')}] PhotoRec 7.2 W6: corrupted_reps={succ_cor}/18 ok (carved={carved_cor}), "
            f"repaired_cv={succ_cv}/6 ok (carved={carved_cv}, openable={open_cv})\n"
        )
    with COC_FILE.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            now.strftime("%Y-%m-%d %H:%M"),
            "W6-PHOTOREC-R1..R3",
            "week6_photorec_replication_and_cv",
            "04_TOOL_OUTPUT/photorec_rep & 05_RAW_RESULTS/week6",
            f"photorec_rep_runs.csv SHA256={sha256_file(rep_csv)[:16]}; photorec_repaired_check.csv SHA256={sha256_file(cv_csv)[:16]}",
            OPERATOR,
            f"PhotoRec R1-R3 on corrupted .dd: {succ_cor}/18 ok, carved={carved_cor}; repaired CV: {succ_cv}/6 ok, carved={carved_cv} (openable={open_cv})",
        ])

    print(f"PhotoRec W6 corrupted R1-R3: {succ_cor}/18 ok, carved={carved_cor}")
    print(f"PhotoRec W6 repaired cross-val: {succ_cv}/6 ok, carved={carved_cv}, openable={open_cv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

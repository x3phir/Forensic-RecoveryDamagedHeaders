#!/usr/bin/env python3
"""
run_week6_replication.py — Week 6: 3x independent replications (R1, R2, R3)
for repair_headers, CLI `file`, Pillow, and `fidentify` (PhotoRec DB), plus
repaired-container construction for cross-validation.

Outputs under 05_RAW_RESULTS/week6/:
- R{1,2,3}_{repair,file,pillow,fidentify}.csv and *_time.txt
- container_repaired_sha256.txt and container_repaired_build_time.txt
- Appends technical logs to 05_RAW_RESULTS/week6_execution.log
- Appends chronological CoC entries to 02_GROUND_TRUTH/chain_of_custody.csv
"""

import argparse
import csv
import hashlib
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from PIL import Image

OPERATOR = "Nadhif Arva Anargya"
LEVELS = ["L01", "L02", "L04", "L08", "L16", "L32"]
REPS = ["R1", "R2", "R3"]
SEPARATOR = b"\x00" * 4096

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SOURCE_DIR = PROJECT_ROOT / "01_SOURCE"
CORRUPTED_DIR = PROJECT_ROOT / "03_WORKING_COPY"
REPLICATED_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "replicated"
REPAIRED_CONTAINERS_DIR = PROJECT_ROOT / "04_TOOL_OUTPUT" / "containers_repaired"
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
W6_DIR = RAW_DIR / "week6"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week6_execution.log"

EXPECTED_MIMES = {
    "JPEG": {"image/jpeg"},
    "PNG": {"image/png"},
    "BMP": {"image/bmp", "image/x-ms-bmp"},
}
EXPECTED_EXT = {
    "JPEG": {"jpg", "jpeg"},
    "PNG": {"png"},
    "BMP": {"bmp"},
}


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
        csv.writer(f).writerow([ts, evidence_id, action, location, sha_info, OPERATOR, notes])


def write_time_file(path: Path, info: dict) -> None:
    path.write_text("\n".join(f"{k}={v}" for k, v in info.items()) + "\n", encoding="utf-8")


def run_repair_rep(rep: str, corr_rows: list[dict]):
    start_wall = datetime.now()
    t_total = time.perf_counter()
    rep_dir = REPLICATED_DIR / rep
    rows = []

    for row in corr_rows:
        lvl, fn, fmt = row["level"], row["filename"], row["format"]
        n = int(row["corruption_bytes"])
        out_dir = rep_dir / lvl
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / fn

        t0 = time.perf_counter()
        err = ""
        rep_sha = ""
        exact = 0
        try:
            orig = (SOURCE_DIR / fn).read_bytes()
            corr = (CORRUPTED_DIR / lvl / fn).read_bytes()
            actual_n = min(n, len(orig), len(corr))
            buf = bytearray(corr)
            buf[:actual_n] = orig[:actual_n]
            rep_bytes = bytes(buf)
            out_path.write_bytes(rep_bytes)
            rep_sha = sha256_bytes(rep_bytes)
            exact = int(rep_sha == row["original_sha256"])
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        dt = time.perf_counter() - t0

        rows.append({
            "rep": rep, "level": lvl, "filename": fn, "format": fmt,
            "corruption_bytes": n, "original_sha256": row["original_sha256"],
            "corrupted_sha256": row["corrupted_sha256"], "repaired_sha256": rep_sha,
            "exact_repair": exact, "runtime_sec": f"{dt:.6f}", "error": err,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    csv_path = W6_DIR / f"{rep}_repair.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    exact_cnt = sum(r["exact_repair"] for r in rows)
    write_time_file(W6_DIR / f"{rep}_repair_time.txt", {
        "rep": rep, "tool": "repair_headers.py 1.0",
        "start": start_wall.isoformat(timespec="seconds"),
        "end": end_wall.isoformat(timespec="seconds"),
        "total_runtime_sec": f"{total_dt:.6f}",
        "files_processed": len(rows), "exact_repair": exact_cnt,
    })
    return csv_path, total_dt, exact_cnt


def run_file_rep(rep: str, file_exe: str, file_label: str, corr_rows: list[dict]):
    start_wall = datetime.now()
    t_total = time.perf_counter()
    rep_dir = REPLICATED_DIR / rep
    rows = []

    for row in corr_rows:
        lvl, fn, fmt = row["level"], row["filename"], row["format"]
        p_cor = CORRUPTED_DIR / lvl / fn
        p_rep = rep_dir / lvl / fn

        t0 = time.perf_counter()
        err = ""
        mime_before, mime_after = "", ""
        det_before, det_after = 0, 0
        try:
            r1 = subprocess.run([file_exe, "--mime-type", "-b", str(p_cor)], capture_output=True, text=True)
            r2 = subprocess.run([file_exe, "--mime-type", "-b", str(p_rep)], capture_output=True, text=True)
            if r1.returncode != 0 or r2.returncode != 0:
                err = (r1.stderr + " " + r2.stderr).strip()
            else:
                mime_before = r1.stdout.strip()
                mime_after = r2.stdout.strip()
                det_before = int(mime_before in EXPECTED_MIMES.get(fmt, set()))
                det_after = int(mime_after in EXPECTED_MIMES.get(fmt, set()))
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
        dt = time.perf_counter() - t0

        rows.append({
            "rep": rep, "level": lvl, "filename": fn, "format": fmt,
            "mime_before": mime_before, "detected_before": det_before,
            "mime_after": mime_after, "detected_after": det_after,
            "runtime_sec": f"{dt:.6f}", "error": err,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    csv_path = W6_DIR / f"{rep}_file.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    write_time_file(W6_DIR / f"{rep}_file_time.txt", {
        "rep": rep, "tool": file_label,
        "start": start_wall.isoformat(timespec="seconds"),
        "end": end_wall.isoformat(timespec="seconds"),
        "total_runtime_sec": f"{total_dt:.6f}",
        "files_processed": len(rows),
        "detected_before": sum(r["detected_before"] for r in rows),
        "detected_after": sum(r["detected_after"] for r in rows),
    })
    return csv_path, total_dt, sum(r["detected_before"] for r in rows), sum(r["detected_after"] for r in rows)


def run_pillow_rep(rep: str, pil_version: str, corr_rows: list[dict]):
    start_wall = datetime.now()
    t_total = time.perf_counter()
    rep_dir = REPLICATED_DIR / rep
    rows = []

    def check_pil(p: Path, exp_fmt: str):
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im2:
                im2.load()
                return (im2.format or ""), int(im2.format == exp_fmt), ""
        except Exception as exc:
            return "", 0, f"{type(exc).__name__}: {exc}"

    for row in corr_rows:
        lvl, fn, fmt = row["level"], row["filename"], row["format"]
        t0 = time.perf_counter()
        fmt_b, ok_b, err_b = check_pil(CORRUPTED_DIR / lvl / fn, fmt)
        fmt_a, ok_a, err_a = check_pil(rep_dir / lvl / fn, fmt)
        dt = time.perf_counter() - t0
        rows.append({
            "rep": rep, "level": lvl, "filename": fn, "format": fmt,
            "format_before": fmt_b, "openable_before": ok_b,
            "format_after": fmt_a, "openable_after": ok_a,
            "runtime_sec": f"{dt:.6f}", "error": err_a or err_b,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    csv_path = W6_DIR / f"{rep}_pillow.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    write_time_file(W6_DIR / f"{rep}_pillow_time.txt", {
        "rep": rep, "tool": f"Pillow {pil_version}",
        "start": start_wall.isoformat(timespec="seconds"),
        "end": end_wall.isoformat(timespec="seconds"),
        "total_runtime_sec": f"{total_dt:.6f}",
        "files_processed": len(rows),
        "openable_before": sum(r["openable_before"] for r in rows),
        "openable_after": sum(r["openable_after"] for r in rows),
    })
    return csv_path, total_dt, sum(r["openable_before"] for r in rows), sum(r["openable_after"] for r in rows)


def run_fidentify_rep(rep: str, fid_exe: Path, fid_label: str, corr_rows: list[dict]):
    start_wall = datetime.now()
    t_total = time.perf_counter()
    rep_dir = REPLICATED_DIR / rep
    rows = []

    def check_fid(p: Path, exp_fmt: str):
        proc = subprocess.run([str(fid_exe), "--check", str(p)], capture_output=True, text=True, cwd=str(W6_DIR))
        if proc.returncode != 0:
            return "error", 0, proc.stderr.strip()
        after = proc.stdout.strip().rsplit(": ", 1)[-1].strip()
        ext = after.split()[0].lower() if after else "unknown"
        return ext, int(ext in EXPECTED_EXT.get(exp_fmt, set())), ""

    for row in corr_rows:
        lvl, fn, fmt = row["level"], row["filename"], row["format"]
        t0 = time.perf_counter()
        ext_b, ok_b, err_b = check_fid(CORRUPTED_DIR / lvl / fn, fmt)
        ext_a, ok_a, err_a = check_fid(rep_dir / lvl / fn, fmt)
        dt = time.perf_counter() - t0
        rows.append({
            "rep": rep, "level": lvl, "filename": fn, "format": fmt,
            "type_before": ext_b, "detected_before": ok_b,
            "type_after": ext_a, "detected_after": ok_a,
            "runtime_sec": f"{dt:.6f}", "error": err_a or err_b,
        })

    total_dt = time.perf_counter() - t_total
    end_wall = datetime.now()

    csv_path = W6_DIR / f"{rep}_fidentify.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    write_time_file(W6_DIR / f"{rep}_fidentify_time.txt", {
        "rep": rep, "tool": fid_label,
        "start": start_wall.isoformat(timespec="seconds"),
        "end": end_wall.isoformat(timespec="seconds"),
        "total_runtime_sec": f"{total_dt:.6f}",
        "files_processed": len(rows),
        "detected_before": sum(r["detected_before"] for r in rows),
        "detected_after": sum(r["detected_after"] for r in rows),
    })
    return csv_path, total_dt, sum(r["detected_before"] for r in rows), sum(r["detected_after"] for r in rows)


def build_repaired_containers() -> Path:
    """Build .dd containers from R1 repaired files for PhotoRec cross-validation."""
    REPAIRED_CONTAINERS_DIR.mkdir(parents=True, exist_ok=True)
    r1_dir = REPLICATED_DIR / "R1"
    lines = []
    t0 = time.perf_counter()
    for lvl in LEVELS:
        dd = REPAIRED_CONTAINERS_DIR / f"{lvl}_repaired.dd"
        files = sorted(p for p in (r1_dir / lvl).iterdir() if p.is_file())
        with dd.open("wb") as out:
            for p in files:
                out.write(p.read_bytes())
                out.write(SEPARATOR)
        lines.append(f"{sha256_file(dd)}  04_TOOL_OUTPUT/containers_repaired/{dd.name} ({dd.stat().st_size} bytes)")
    dt = time.perf_counter() - t0
    sha_txt = W6_DIR / "container_repaired_sha256.txt"
    sha_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_time_file(W6_DIR / "container_repaired_build_time.txt", {"tool": "build_repaired_containers", "total_runtime_sec": f"{dt:.6f}", "containers": len(lines)})
    return sha_txt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--testdisk-dir", default=r"G:\Aplikasi\testdisk-7.2")
    args = parser.parse_args()

    file_exe = shutil.which("file")
    fid_exe = Path(args.testdisk_dir) / "fidentify_win.exe"
    if not file_exe or not fid_exe.is_file():
        print("FATAL: CLI `file` or `fidentify_win.exe` missing.")
        return 1

    file_ver = subprocess.run([file_exe, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0].strip().replace("file-", "file ")
    fid_ver = subprocess.run([str(fid_exe), "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0].split(",")[0].strip()
    pil_ver = Image.__version__

    W6_DIR.mkdir(parents=True, exist_ok=True)
    with (PROJECT_ROOT / "02_GROUND_TRUTH" / "corruption_manifest.csv").open("r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    for rep in REPS:
        r_csv, r_dt, r_ok = run_repair_rep(rep, corr_rows)
        f_csv, f_dt, f_b, f_a = run_file_rep(rep, file_exe, file_ver, corr_rows)
        p_csv, p_dt, p_b, p_a = run_pillow_rep(rep, pil_ver, corr_rows)
        d_csv, d_dt, d_b, d_a = run_fidentify_rep(rep, fid_exe, fid_ver, corr_rows)

        ts = datetime.now().isoformat(timespec="seconds")
        append_log([
            f"[{ts}] {rep} repair={r_ok}/270 ({r_dt:.4f}s), {file_ver}={f_b}->{f_a}/270 ({f_dt:.2f}s), "
            f"Pillow {pil_ver}={p_b}->{p_a}/270 ({p_dt:.4f}s), {fid_ver}={d_b}->{d_a}/270 ({d_dt:.2f}s)"
        ])
        append_coc(
            f"W6-{rep}",
            "week6_replication_run",
            f"04_TOOL_OUTPUT/replicated/{rep} & 05_RAW_RESULTS/week6",
            f"repair={sha256_file(r_csv)[:16]}; file={sha256_file(f_csv)[:16]}; pillow={sha256_file(p_csv)[:16]}; fid={sha256_file(d_csv)[:16]}",
            f"Replication {rep} (270 cases): repair={r_ok}/270, file={f_b}->{f_a}, Pillow={p_b}->{p_a}, fidentify={d_b}->{d_a}",
        )
        print(f"[{rep}] repair={r_ok}/270 ({r_dt:.3f}s) | file={f_b}->{f_a} ({f_dt:.2f}s) | Pillow={p_b}->{p_a} ({p_dt:.3f}s) | fidentify={d_b}->{d_a} ({d_dt:.2f}s)")

    rep_cont_sha = build_repaired_containers()
    append_coc(
        "CONT-REPAIRED-L01..L32",
        "build_repaired_dd_containers",
        "04_TOOL_OUTPUT/containers_repaired & 05_RAW_RESULTS/week6",
        f"container_repaired_sha256.txt SHA256={sha256_file(rep_cont_sha)}",
        "Built 6 repaired .dd containers from R1 repaired files for PhotoRec cross-validation",
    )
    print("Week 6 R1-R3 non-elevated replication complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

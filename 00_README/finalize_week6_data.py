#!/usr/bin/env python3
"""
finalize_week6_data.py — Week 6: Aggregate R1, R2, R3 replications and cross-tool
validation into final canonical dataset & summary tables.

Reads:
- 02_GROUND_TRUTH/corruption_manifest.csv
- 05_RAW_RESULTS/week6/R{1,2,3}_{repair,file,pillow,fidentify}.csv
- 05_RAW_RESULTS/week6/photorec_rep_runs.csv
- 05_RAW_RESULTS/week6/photorec_repaired_check.csv

Writes:
- 05_RAW_RESULTS/master_results.csv (Canonical 25-col Module §6.G + §8.1, R1..R3)
- 06_ANALYSIS/replication_summary.csv (reproducibility_rate, median, IQR, min, max)
- 06_ANALYSIS/cross_tool_comparison.csv (paired case-by-case agreement/disagreement)
- Appends technical log to 05_RAW_RESULTS/week6_execution.log
- Appends CoC entry to 02_GROUND_TRUTH/chain_of_custody.csv
"""

import csv
import hashlib
import shutil
import statistics
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image

OPERATOR = "Nadhif Arva Anargya"
STUDENT_ID = "DF07"
REPS = ["R1", "R2", "R3"]

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
RAW_DIR = PROJECT_ROOT / "05_RAW_RESULTS"
W6_DIR = RAW_DIR / "week6"
ANALYSIS_DIR = PROJECT_ROOT / "06_ANALYSIS"
COC_FILE = PROJECT_ROOT / "02_GROUND_TRUTH" / "chain_of_custody.csv"
LOG_FILE = RAW_DIR / "week6_execution.log"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def iqr(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    qs = statistics.quantiles(values, n=4)
    return qs[2] - qs[0]


def load_rep_map(prefix: str) -> dict[tuple[str, str, str], dict]:
    out = {}
    for rep in REPS:
        with (W6_DIR / f"{rep}_{prefix}.csv").open("r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                out[(rep, r["level"], r["filename"])] = r
    return out


def main() -> int:
    pr_runs_path = W6_DIR / "photorec_rep_runs.csv"
    pr_cv_path = W6_DIR / "photorec_repaired_check.csv"
    if not pr_runs_path.is_file() or not pr_cv_path.is_file():
        print("FATAL: PhotoRec Week 6 outputs missing. Run run_week6_photorec_rep.py first.")
        return 1

    file_exe = shutil.which("file")
    file_ver = subprocess.run([file_exe, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0].strip().replace("file-", "file ") if file_exe else "file 5.45"
    pil_ver = f"Pillow {Image.__version__}"
    fid_ver = "fidentify 7.2"
    pr_ver = "PhotoRec 7.2 (photorec_win.exe)"
    rep_ver = "repair_headers.py 1.0"

    with (PROJECT_ROOT / "02_GROUND_TRUTH" / "corruption_manifest.csv").open("r", encoding="utf-8") as f:
        corr_rows = list(csv.DictReader(f))

    rep_map = load_rep_map("repair")
    file_map = load_rep_map("file")
    pil_map = load_rep_map("pillow")
    fid_map = load_rep_map("fidentify")

    with pr_runs_path.open("r", encoding="utf-8") as f:
        pr_map = {(r["rep"], r["level"]): r for r in csv.DictReader(f)}

    master_rows = []
    for rep in REPS:
        for row in corr_rows:
            lvl, fn, fmt = row["level"], row["filename"], row["format"]
            n = int(row["corruption_bytes"])
            src_idx = fn.rsplit(".", 1)[0].split("_")[-1]
            offset_range = f"{row['offset_start']}-{row['offset_end']}"

            rr = rep_map[(rep, lvl, fn)]
            fr = file_map[(rep, lvl, fn)]
            plr = pil_map[(rep, lvl, fn)]
            fdr = fid_map[(rep, lvl, fn)]
            pr = pr_map[(rep, lvl)]

            exact_rep = int(rr["exact_repair"])
            open_b = int(plr["openable_before"])
            open_a = int(plr["openable_after"])
            det_f = int(fr["detected_after"])
            det_p = int(plr["openable_after"])
            det_d = int(fdr["detected_after"])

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
                "opens_before": open_b,
                "repair_attempted": 1,
                "opens_after": open_a,
                "hash_after_repair_match": exact_rep,
                "sha256_before": rr["corrupted_sha256"],
                "sha256_after": rr["repaired_sha256"],
            }

            master_rows.append({
                **common,
                "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-{rep}-repair",
                "tool": rep_ver,
                "identified_type": "NA",
                "detected": "NA",
                "tp": exact_rep, "fp": 0, "tn": 0, "fn": 1 - exact_rep,
                "runtime_sec": rr["runtime_sec"],
                "notes": rr["error"] or "exact ground-truth prefix restore",
            })
            master_rows.append({
                **common,
                "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-{rep}-file",
                "tool": file_ver,
                "identified_type": fr["mime_after"] or "UNKNOWN",
                "detected": det_f,
                "tp": det_f, "fp": 0, "tn": 0, "fn": 1 - det_f,
                "runtime_sec": fr["runtime_sec"],
                "notes": fr["error"] or f"before={fr['mime_before']}; after={fr['mime_after']}",
            })
            master_rows.append({
                **common,
                "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-{rep}-pillow",
                "tool": pil_ver,
                "identified_type": plr["format_after"] or "UNKNOWN",
                "detected": det_p,
                "tp": det_p, "fp": 0, "tn": 0, "fn": 1 - det_p,
                "runtime_sec": plr["runtime_sec"],
                "notes": plr["error"] or "open+verify+load OK",
            })
            master_rows.append({
                **common,
                "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-{rep}-fidentify",
                "tool": fid_ver,
                "identified_type": fdr["type_after"],
                "detected": det_d,
                "tp": det_d, "fp": 0, "tn": 0, "fn": 1 - det_d,
                "runtime_sec": fdr["runtime_sec"],
                "notes": fdr["error"] or f"before={fdr['type_before']}; after={fdr['type_after']}",
            })

            pr_ran = pr["status"] == "SUCCESS"
            pr_carved = int(pr["carved_files"]) > 0
            if not pr_ran:
                pr_id, pr_det, pr_tp, pr_fp, pr_tn, pr_fn = "FAILED_RUN", "NA", "NA", "NA", "NA", "NA"
                pr_note = f"FAILED RUN on {lvl}.dd: {pr['error']}"
            elif pr_carved:
                pr_id, pr_det, pr_tp, pr_fp, pr_tn, pr_fn = fmt, 1, 1, 0, 0, 0
                pr_note = f"Carved {pr['carved_files']} file(s) from {lvl}.dd"
            else:
                pr_id, pr_det, pr_tp, pr_fp, pr_tn, pr_fn = "NONE (0 carved)", 0, 0, 0, 0, 1
                pr_note = f"PhotoRec rc=0 on {lvl}.dd: 0 files carved"

            master_rows.append({
                **common,
                "case_id": f"DF07-{fmt}-{src_idx}-{lvl}-{rep}-photorec",
                "tool": pr_ver,
                "identified_type": pr_id,
                "detected": pr_det,
                "tp": pr_tp, "fp": pr_fp, "tn": pr_tn, "fn": pr_fn,
                "repair_attempted": 0,
                "opens_after": "NA",
                "hash_after_repair_match": "NA",
                "sha256_after": "NA",
                "runtime_sec": pr["runtime_sec"],
                "notes": pr_note,
            })

    master_fields = [
        "student_id", "case_id", "scenario", "source_id", "file_type", "evidence_type",
        "corruption_bytes", "corruption_offset", "tool", "ground_truth_id", "ground_truth",
        "identified_type", "detected", "tp", "fp", "tn", "fn",
        "opens_before", "repair_attempted", "opens_after", "hash_after_repair_match",
        "sha256_before", "sha256_after", "runtime_sec", "notes",
    ]
    master_csv = RAW_DIR / "master_results.csv"
    with master_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=master_fields)
        w.writeheader()
        w.writerows(master_rows)

    # Replication summary per tool (R1, R2, R3 consistency + runtime median/IQR)
    ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
    rep_summary = []
    tools = sorted({r["tool"] for r in master_rows})
    for tool in tools:
        t_rows = [r for r in master_rows if r["tool"] == tool]
        rts = [float(r["runtime_sec"]) for r in t_rows]
        by_case = {}
        for r in t_rows:
            key = (r["scenario"], r["source_id"])
            by_case.setdefault(key, []).append((r["identified_type"], r["detected"], r["hash_after_repair_match"]))
        identical_cases = sum(1 for vals in by_case.values() if len(set(vals)) == 1)
        repro_rate = identical_cases / len(by_case)
        rep_summary.append({
            "tool": tool,
            "cases_per_rep": len(by_case),
            "replications": len(REPS),
            "total_rows": len(t_rows),
            "identical_across_R1_R2_R3": identical_cases,
            "reproducibility_rate": f"{repro_rate:.4f}",
            "median_runtime_sec": f"{statistics.median(rts):.6f}",
            "iqr_runtime_sec": f"{iqr(rts):.6f}",
            "min_runtime_sec": f"{min(rts):.6f}",
            "max_runtime_sec": f"{max(rts):.6f}",
        })

    rep_summary_csv = ANALYSIS_DIR / "replication_summary.csv"
    with rep_summary_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rep_summary[0].keys()))
        w.writeheader()
        w.writerows(rep_summary)

    # Cross-tool paired comparison (270 unique cases, R1 canonical view)
    cross_rows = []
    for row in corr_rows:
        lvl, fn, fmt = row["level"], row["filename"], row["format"]
        fr = file_map[("R1", lvl, fn)]
        plr = pil_map[("R1", lvl, fn)]
        fdr = fid_map[("R1", lvl, fn)]
        pr = pr_map[("R1", lvl)]

        pr_before = int(int(pr["carved_files"]) > 0 and pr["status"] == "SUCCESS")
        before_vec = [int(fr["detected_before"]), int(fdr["detected_before"]), pr_before, int(plr["openable_before"])]
        after_vec = [int(fr["detected_after"]), int(fdr["detected_after"]), int(plr["openable_after"])]

        cross_rows.append({
            "level": lvl,
            "filename": fn,
            "format": fmt,
            "file_before": fr["detected_before"],
            "fidentify_before": fdr["detected_before"],
            "photorec_before": pr_before,
            "pillow_before": plr["openable_before"],
            "before_all_agree": int(len(set(before_vec)) == 1),
            "file_after": fr["detected_after"],
            "fidentify_after": fdr["detected_after"],
            "pillow_after": plr["openable_after"],
            "after_all_agree": int(len(set(after_vec)) == 1),
        })

    cross_csv = ANALYSIS_DIR / "cross_tool_comparison.csv"
    with cross_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cross_rows[0].keys()))
        w.writeheader()
        w.writerows(cross_rows)

    now = datetime.now()
    m_sha = sha256_file(master_csv)
    rs_sha = sha256_file(rep_summary_csv)
    ct_sha = sha256_file(cross_csv)

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(
            f"[{now.isoformat(timespec='seconds')}] Finalized Week 6 data: master_results.csv={len(master_rows)} rows (sha256={m_sha}), "
            f"replication_summary.csv (sha256={rs_sha}), cross_tool_comparison.csv (sha256={ct_sha})\n"
        )
    with COC_FILE.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            now.strftime("%Y-%m-%d %H:%M"),
            "W6-FINAL-DATASET",
            "week6_dataset_finalization",
            "05_RAW_RESULTS & 06_ANALYSIS",
            f"master_results.csv SHA256={m_sha[:16]}; replication_summary.csv SHA256={rs_sha[:16]}; cross_tool_comparison.csv SHA256={ct_sha[:16]}",
            OPERATOR,
            f"Finalized master_results.csv ({len(master_rows)} rows across R1-R3), replication_summary.csv, and cross_tool_comparison.csv",
        ])

    print(f"Finalized master_results.csv: {len(master_rows)} rows")
    print(f"Saved: {rep_summary_csv}, {cross_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

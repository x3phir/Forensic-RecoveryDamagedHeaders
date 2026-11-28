# Pre-Registration — DF07: Detection and Recovery of Files with Damaged Headers

## Date

2026-10-07

---

## 1. Hypotheses

### H1 (RQ1 — Failure Threshold)

As the number of corrupted header bytes increases from 1 to 32, the proportion
of files that fail identification/opening will increase monotonically or remain
constant — it will never decrease.

Rationale: Overwriting more header bytes can only remove more structural
information, so detection/openability should not improve with more corruption.

### H2 (RQ2 — Tool Differences)

Signature-based tools (e.g., `file`) and image parsers (e.g., Pillow) may have
**different** failure thresholds for the same corruption level, because they use
different detection mechanisms:

- `file`: relies on magic-byte patterns (typically the first few bytes).
- Pillow: attempts to parse the full header structure.

We do **not** predict which will be more resilient — this is what the experiment
measures.

### H3 (RQ3 — Repair Effectiveness)

Repair using exact ground-truth bytes should achieve:
- **100% exact repair** (byte-identical restoration) for all corruption levels,
  because the repair simply copies back the original bytes.

If exact repair is less than 100%, the cause must be investigated (e.g., a bug
in the repair script, or a format-specific complication).

---

## 2. Analysis Plan

### Primary Metrics

| Metric | Definition | Per |
|--------|-----------|-----|
| Detection rate | (correctly identified files) / (total tested files) | format × level × tool |
| Openability rate | (successfully opened files) / (total tested files) | format × level |
| Functional repair rate | (functionally recovered files) / (total repaired files) | format × level |
| Exact repair rate | (SHA-256 matching files) / (total repaired files) | format × level |

### Threshold Metrics

| Threshold | Definition |
|-----------|-----------|
| First-failure | Smallest L where ≥1 file fails |
| Majority-failure | Smallest L where >50% files fail |

Computed per format × tool.

### Visualization Plan

1. Detection rate vs corruption level (line chart, one line per format, separate panels per tool).
2. Repair success vs corruption level (grouped bar chart).
3. Format comparison at each level (heatmap or grouped bar).
4. Tool comparison at each level (paired line chart).
5. Error-type distribution table.
6. Runtime box plot if sufficient data.

### Statistical Considerations

- With 15 files per format and 6 levels, cell sizes are small (N=15).
- We report rates and thresholds; formal hypothesis testing (e.g., chi-square)
  may lack power and is not required by the module.
- Reproducibility is assessed via 3 replicate runs (`R1`, `R2`, `R3`).
- Canonical `case_id` format (`DF07-{FORMAT}-{ID}-{LEVEL}-R{RUN}-{TOOL}`) and the unified
  25-column Data Dictionary (Module §6.G + §8.1) are specified in
  `08_REPORT/pre_registration.md` and `08_REPORT/SUBMISSION_MINGGU_02.md`.
- Failed runs are never deleted; see `00_README/research_contract.md` §8–9.

---

## 3. Stopping Rules

The experiment will stop and investigate if:
- Baseline hash integrity is violated.
- Corruption does not match the manifest.
- A tool produces output that cannot be interpreted.
- Results show non-monotonic failure rates (improvement with more corruption)
  without an identifiable cause.

---

## 4. Declaration

This pre-registration was written before any experimental data was collected.
All definitions and analysis plans are independent of future results.

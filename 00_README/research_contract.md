# Research Contract — DF07: Detection and Recovery of Files with Damaged Headers

## Date Frozen

2026-10-07

---

## 1. Research Questions

### RQ1

At what header corruption level do JPEG, PNG, and BMP files begin to fail
identification (by signature-based tools) or opening (by image parsers)?

### RQ2

Do signature-based tools (e.g., `file`, PhotoRec) and image parsers (e.g., Pillow)
have different failure thresholds for the same corrupted inputs?

### RQ3

How effective is simple header repair — restoring the exact original bytes from
ground truth — in recovering file identification, openability, and byte-identical
integrity?

---

## 2. Source Counts

| Format | Count |
|--------|-------|
| JPEG   | 15    |
| PNG    | 15    |
| BMP    | 15    |
| **Total** | **45** |

All source images are synthetically generated with deterministic random seeds.

---

## 3. Corruption Levels

| Level Label | Bytes Overwritten |
|-------------|-------------------|
| L01         | 1                 |
| L02         | 2                 |
| L04         | 4                 |
| L08         | 8                 |
| L16         | 16                |
| L32         | 32                |

Total corrupted files: 45 sources × 6 levels = **270**.

---

## 4. Corruption Rule

- Starting offset: **0** (beginning of file).
- Corruption value: **0x00**.
- Method: overwrite the first N bytes of a **copy** of the source file with 0x00.
- The original source file is **never** modified.

---

## 5. Definitions of Success and Failure

### 5.1 Detection Success (Signature-Based)

A corrupted file is **detected successfully** if the tool correctly identifies its
original file type (JPEG, PNG, or BMP).

A corrupted file **fails detection** if the tool reports:
- a different file type, OR
- "data", "unknown", or equivalent non-specific classification.

### 5.2 Openability Success (Parser-Based)

A corrupted file is **openable** if the image parser (Pillow) can:
1. Open the file without raising an exception, AND
2. Report a format matching the ground-truth format.

A corrupted file **fails openability** if:
- the parser raises an exception, OR
- the parser reports no format or a wrong format.

### 5.3 Functional Repair Success

A repaired file achieves **functional recovery** if:
1. The repaired file is detected as the correct type by `file`, AND
2. The repaired file can be opened and validated by Pillow without error.

### 5.4 Exact Repair Success

A repaired file achieves **exact repair** if:
- SHA-256(repaired file) == SHA-256(original source file).

### 5.5 Recovery Success (Carving)

A carved/recovered file is **recovered successfully** if:
1. The carving tool produces an output file, AND
2. That output file can be validated as the correct type, AND
3. The output file can be opened by an image parser.

Note: A file existing in the output directory with the correct extension is
**not** sufficient evidence of recovery. Independent validation is required.

---

## 6. Threshold Definitions

### 6.1 First-Failure Threshold

The **smallest corruption level** at which **at least one** tested file
(within a given format × tool combination) fails.

### 6.2 Majority-Failure Threshold

The **smallest corruption level** at which **more than 50%** of the tested files
(within a given format × tool combination) fail.

### Calculation Rule

Thresholds are calculated **separately** for each:
- file format (JPEG, PNG, BMP)
- detection tool (`file`, Pillow, PhotoRec, optional second tool)

Thresholds from different tools must **not** be merged into a single universal value.

---

## 7. Replication Rule

- Each main experimental configuration must be executed at least **3 times** (R1, R2, R3).
- All three runs must be preserved with unique identifiers.
- Reproducibility rate = (number of identical-output runs) / (total runs).

---

## 8. What Constitutes a Failed Run

A run is **failed** if:
- the tool crashes or produces no output, OR
- the output is incomplete (not all expected files are processed), OR
- the output is corrupt or unparseable.

A failed run is **data**. It must be:
- preserved with its full context (tool, version, input, error, timestamp),
- included in reproducibility analysis,
- never deleted or replaced.

---

## 9. Excluded Cases

No cases are excluded a priori.

If a case must be excluded post-hoc (e.g., due to a tool bug unrelated to the
experiment), the exclusion must be:
1. documented with justification,
2. listed in the final paper's limitations section,
3. reflected in the denominator adjustments.

---

## 10. Validation Contract

The following independence constraints must hold:

1. **Ground truth** is established **before** any tool is run.
2. **Success/failure definitions** are fixed **before** any result is observed.
3. **Threshold definitions** do not depend on the measured thresholds.
4. **Repair** uses only the matching ground-truth source — no trial-and-error.
5. **Results** (measured values) are separated from **Discussion** (interpretation).

---

## 11. Case ID Scheme & Canonical CSV Schema

Format: `DF07-{FORMAT}-{ID}-{LEVEL}-{RUN}-{TOOL}`

Examples:
- `DF07-JPEG-01-L08-R1-file`
- `DF07-PNG-05-L16-R2-pillow`
- `DF07-BMP-12-L32-R1-repair`

All aggregated result CSVs (`master_results.csv` and stage outputs) must follow the canonical 25-column Data Dictionary (Module §6.G + §8.1) defined in `08_REPORT/pre_registration.md` §6 and `08_REPORT/SUBMISSION_MINGGU_02.md` §5.

---

## 12. Review Criterion

> Could the result of any experiment force us to change any definition above?

If yes → the contract must be revised **before** experimentation begins.

Current assessment: **No.** The definitions above are independent of future results.

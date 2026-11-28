# Prompt 02 Handoff Report — Scientific Data Audit and Verified Analysis Matrix

**Document ID:** HND-002  
**Phase:** Prompt 02 — Raw dataset audit, exclusions, annotations, verified analysis matrix  
**Date:** 2026-11-28  
**Auditor:** Autonomous Agent Protocol  
**Status:** COMPLETE — BLOCKED AT CLAUDE REVIEW GATE (D-005 ACCEPTANCE MANDATORY BEFORE PROMPT 03)  

---

### Commands Executed and Exit Status
1. `.venv\Scripts\python.exe -m crc_analyst.data_audit` — Exit Status: 0
2. `.venv\Scripts\pytest.exe -v tests/test_data_integrity.py` — Exit Status: 0 (8/8 passed in 26.94s)
3. `.venv\Scripts\ruff.exe check src/ tests/` — Exit Status: 0 (clean, 0 warnings/errors)

---

### Files Created / Changed
- **Created Modules & Code:**
  - `src/crc_analyst/data_audit.py` (complete, deterministic audit engine)
  - `tests/test_data_integrity.py` (8 automated integrity test cases)
  - `notebooks/01_data_audit.ipynb` (executed Jupyter exploration notebook)
- **Created Data Artifacts (in `data/processed/`):**
  - `data/processed/analysis_matrix.parquet` (7,429,153 bytes; 2,340 samples × 2,543 MSPs)
  - `data/processed/sample_metadata.csv` (603,370 bytes; all 34 original columns + `target_binary`, `is_adenoma`, `eligible_primary_proposed`)
  - `data/processed/adenoma_metadata.csv` (52,854 bytes; 211 isolated adenomas)
  - `data/processed/feature_annotations.csv` (748,249 bytes; 2,543 GTDB r220 annotations aligned to matrix)
- **Created Reports & Summaries (in `reports/`):**
  - `reports/data_audit_report.md` (comprehensive 10-section narrative audit report)
  - `reports/data_audit_summary.json` (machine-readable audit summary with reported vs verified table)
  - `reports/sample_exclusion_report.csv` (130,221 bytes; cross-tabulation of all 2,340 samples)
  - `reports/cohort_class_distribution.csv` (cohort-by-class distributions pre- and post-exclusion)
  - `reports/participant_duplicates.csv` (audit of 46 repeated individual IDs: 28 longitudinal pairs, 18 ID collisions)
  - `reports/demographic_missingness.csv` (age, gender, BMI missingness by study cohort)
- **Created Figures (in `reports/figures/`):**
  - `reports/figures/cohort_class_distribution.png`
  - `reports/figures/sample_sums_distribution.png`
  - `reports/figures/feature_prevalence_distribution.png`
  - `reports/figures/demographic_missingness.png`
- **Updated Living Governance Files:**
  - `DATA_CARD.md` (updated status to VERIFIED, filled verified counts, resolved discrepancies, added Etalab 2.0 license)
  - `DECISIONS.md` (updated `D-005` to PROPOSED with empirical evidence and recommendation)
  - `TASKS.md` (marked Prompt 02 items done-verified)
  - `MEMORY.md` (recorded verified Prompt 02 artifacts and findings)
  - `CHANGELOG.md` (added 0.2.0-dev entry)

---

### Observed Results (Not Estimates)
- **Total Samples in Metadata:** Exactly 2,340 (Match)
- **Total MSPs in Abundance TSV:** Exactly 2,543 (Match)
- **Pre-exclusion Classes:** Healthy 1,128, CRC 1,001, Adenoma 211 (Total: 2,340)
- **Exclusion Columns & Overlap:**
  - `excluded == yes`: Exactly 105 samples (contamination)
  - `to_exclude == yes`: Exactly 202 samples (broader quality)
  - Overlap: Exactly 105 samples have both flags `yes`. `excluded == yes` is a strict subset of `to_exclude == yes` (0 diff).
  - 104 vs 105 Legend Discrepancy Resolved: The legend sheet text states "104 samples contaminated", while the column contains 105 `yes`.
- **Primary Binary Analysis Cohort:** Filtering by `to_exclude` yields exactly 1,953 samples (897 CRC, 1,056 Healthy) and 185 Adenomas.
- **Demographic Missingness:** Age missing 218 (9.3%), Gender missing 240 (10.3%), BMI missing 270 (11.5%). Missingness is heavily clustered by study accession.
- **Participant Duplicates:** Exactly 46 repeated IDs (92 records):
  - 28 pairs are longitudinal timepoints (`t1`/`t2` in PRJDB4176), where `t2` is excluded under `to_exclude`.
  - 18 pairs are cross-study local ID collisions (`1`, `A10`-`A15`, `C10`-`C25`) between separate BioProjects in different countries.
  - Mandatory requirement: Use composite participant key `study_accession + "_" + individual_id`.
- **Cohort Confounding Alert:** In India, `PRJNA397112` is 100% Healthy (74 samples) and `PRJNA531273` is 100% CRC (11 samples). Group-aware validation is essential.
- **Abundance Semantics:** Values represent Meteor mean normalized gene coverage signal across 100 core marker genes per MSP. Zero fraction is 89.80% (5,343,748 zeros / 5,950,620 values). 0 NaN, 0 Inf, 0 negative values. Median sample sum is ~0.00020.
- **License:** Etalab 2.0 (open French public data license, CC-BY compatible).

---

### Tests Passed / Failed
- `tests/test_data_integrity.py`: **8 PASSED**, 0 failed (100% pass rate in 26.94s).
  1. `test_processed_files_exist`: PASSED
  2. `test_sample_metadata_and_matrix_alignment`: PASSED
  3. `test_feature_annotations_and_matrix_alignment`: PASSED
  4. `test_matrix_numeric_integrity`: PASSED
  5. `test_target_binary_mapping`: PASSED
  6. `test_adenoma_isolated_and_excluded_from_binary`: PASSED
  7. `test_primary_binary_proposed_counts`: PASSED
  8. `test_summary_json_consistency`: PASSED
- `ruff check src/ tests/`: **PASSED** (0 errors).

---

### Gate Status (Pass / Fail per Acceptance Criterion)
- **Raw Files Accessible:** PASS (all 3 files verified and read-only)
- **Exact Joins Verified:** PASS (0 difference across samples and MSPs)
- **Every Reported Figure Has Explicit Status:** PASS (18/18 items documented in checklist)
- **Abundance Semantics Verified:** PASS (Meteor mean marker gene coverage signal documented)
- **Tests Pass:** PASS (8/8 integrity tests passed)
- **Deliverables Exist:** PASS (Parquet matrix, metadata CSVs, reports, figures, notebook)
- **Gate Status:** **PASSED / AWAITING CLAUDE REVIEW TO CONVERT D-005 TO ACCEPTED**

---

### Unresolved Issues / Blockers
- **CLAUDE REVIEW GATE (ACTIVE):** Per `AGENTS.md` and Prompt 02 specification, training and split generation are strictly BLOCKED until Claude and the user review and accept this audit report and formally convert `D-005` from **PROPOSED** to **ACCEPTED**.
- **Environmental Note (D-013):** Pure Python, OpenPyXL, PyArrow Parquet, Matplotlib Agg backend, and Pytest run cleanly without error. C-extensions (NumPy random, scikit-learn) remain blocked by Windows Smart App Control until the user toggles SAC or uses WSL/container.

---

### Decisions Requiring Review
- **Decision `D-005` (Sample Exclusion Policy):** Recommended Alternative 2 (`to_exclude == 'yes'`), yielding 1,953 binary samples (897 CRC, 1,056 Healthy) with 211 adenoma samples isolated. Awaiting Claude's formal acceptance.

---

### Executed vs. Not Executed
- **Executed:**
  - Workbook multi-sheet inspection, header parsing, column mapping.
  - Abundance TSV streaming, numeric validation, zero fraction calculation, sample sum calculation.
  - MSP annotation parsing and alignment.
  - Full cross-tabulation of `excluded` and `to_exclude`.
  - Processed matrix and metadata generation (`analysis_matrix.parquet`, `sample_metadata.csv`, `adenoma_metadata.csv`, `feature_annotations.csv`).
  - Reports and diagnostic figure generation (`reports/figures/*.png`).
  - Automated integrity test suite execution (`pytest -v tests/test_data_integrity.py`).
  - Governance updates (`DATA_CARD.md`, `DECISIONS.md`, `TASKS.md`, `MEMORY.md`, `CHANGELOG.md`).
- **Not Executed:**
  - Model fitting or split generation (strictly forbidden prior to Claude review gate).

---

### Next Proposed Phase
- **Prompt 03 — Participant/cohort-aware splits and preprocessing design** (to be executed immediately upon Claude's acceptance of `D-005`).

---

### Artifacts to Send Claude
1. `reports/data_audit_report.md`
2. `reports/data_audit_summary.json`
3. `reports/cohort_class_distribution.csv`
4. `reports/participant_duplicates.csv`
5. `reports/sample_exclusion_report.csv`
6. `reports/demographic_missingness.csv`
7. Pytest output (8/8 passed)

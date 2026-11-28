# Prompt 02-R1 Handoff Report — Targeted Corrections to Scientific Data Audit

**Document ID:** HND-002-R1  
**Phase:** Prompt 02-R1 — Targeted corrections to the Prompt 02 audit (no splits, no training, no new modelling)  
**Date:** 2026-11-28  
**Auditor:** Autonomous Agent Protocol  
**Status:** COMPLETE — D-005 FORMALLY ACCEPTED (AWAITING HUMAN AUDIT ACCEPTANCE)  

---

### Commands Executed and Exit Status
1. `.venv\Scripts\python.exe -c "import numpy, scipy, sklearn, pandas, pyarrow; from sklearn.model_selection import StratifiedGroupKFold; import numpy.random; print('ok')"` — Exit Status: 1 (`ImportError: DLL load failed while importing _stats_pythran: An Application Control policy has blocked this file.`)
2. `.venv\Scripts\python.exe scripts/apply_p02r1_updates.py` — Exit Status: 0
3. `.venv\Scripts\python.exe scripts/generate_report_md.py` — Exit Status: 0
4. `.venv\Scripts\pytest.exe -v tests/test_report_consistency.py tests/test_data_integrity.py` — Exit Status: 0 (13/13 passed in 2.88s)
5. `.venv\Scripts\pytest.exe -v` — Exit Status: 0 (18/18 passed in 39.68s)
6. `.venv\Scripts\ruff.exe check src/ tests/` — Exit Status: 0 (All checks passed)

---

### Files Changed / Created
- **Created / Regenerated Reports & Manifests:**
  - `reports/exclusion_reason_by_cohort.csv` (detailed cross-tabulation of reasons by cohort)
  - `reports/cohort_class_distribution.csv` (regenerated with dual granularities: `study_name`, `country`, `subcohort_key`)
  - `reports/participant_duplicates.csv` (regenerated with one row per sample: 92 rows)
  - `reports/data_audit_summary.json` (updated with exact percentiles, eligible subset sums, and sub-claim verifications)
  - `reports/data_audit_report.md` (programmatically generated strictly from JSON/CSVs, 0 hand-typed numbers)
  - `data/processed_manifest/checksums.json` (SHA-256 and content hashes for processed files)
  - `tests/test_report_consistency.py` (5 automated consistency tests)
  - `reports/handoffs/02_r1_handoff.md` (this formal handoff report)
- **Updated Living Documentation:**
  - `.gitignore` (added rules for `data/processed/*.parquet`, `data/processed/*.csv`, unignored `!data/processed_manifest/`)
  - `DECISIONS.md` (`D-005` converted to ACCEPTED with 3 caveats; `D-013` updated with failing DLL and safe alternatives; `D-014` PROPOSED)
  - `DATA_CARD.md` (relabelled 104 vs 105 to DOCUMENTED_NONMATERIAL; documented sub-claims per component; reported eligible set percentiles)
  - `MEMORY.md` (recorded Prompt 02-R1 state and test results)
  - `TASKS.md` (marked Prompt 02 / 02-R1 done-verified)
  - `CHANGELOG.md` (recorded 0.2.1-dev release entry)

---

### Observed Results (Not Estimates)
- **D-005 Status:** Changed to **ACCEPTED** with 3 mandatory clinical caveats:
  1. *Caveat A (Technical QC Limitation):* Model is trained on dataset-QC-passed adults only; production app cannot verify read-depth/mapping QC, documented as a limitation.
  2. *Caveat B (Intended Use):* Strictly restricted to adults aged 18 and over.
  3. *Caveat C (Post-Surgery Exclusion):* All 28 post-surgery longitudinal repeat samples (`t2` in PRJDB4176) are excluded.
  *(Note: "AUDIT ACCEPTED" is NOT written, reserved for human review).*
- **Sample-Sum Percentiles Reconciled:**
  - Narrative report previously claimed median 0.000204, p05 0.000174, p95 0.000262.
  - JSON summary had median 0.000224836, p05 0.000168869, p95 0.000277432.
  - Exact recomputation from `analysis_matrix.parquet` across all 2,340 samples confirms that the JSON values are 100% mathematically exact.
  - Eligible set (1,953 samples) sum distribution:
    * Min: `0.000067580`
    * 5th Percentile: `0.000170375`
    * Median: `0.000224286`
    * 95th Percentile: `0.000275979`
    * Max: `0.000341801`
  - Smallest non-zero feature value: `0.000000000318` ($3.18 \times 10^{-10}$).
  - Zero-sum sample: `SRS2267553` (PRJNA389927, adenoma, `to_exclude == yes`, `eligible_primary_proposed == False`). Verified excluded.
- **Demographic Missingness Narrative Corrected:**
  - 100% missing cohorts are `PRJNA763023` (100% missing Age, Gender, BMI) and `PRJNA608088` (100% missing Age and BMI; 66.7% missing Gender).
  - `PRJNA447983` has 19.3% missing Gender and 22.9% missing BMI.
  - `PRJNA731589` has 0% missing Age, 0.6% missing Gender, and 0% missing BMI.
  - Replaced fold-imputation advice with: whole-cohort missingness functions as a cohort-identifying shortcut and Model B eligibility is a Prompt 05 decision.
- **Longitudinal Pairs Diagnosis:**
  - All 28 longitudinal pairs in `PRJDB4176` (56 records) are **100% CRC** (pre-surgery `t1` vs post-surgery `t2`). None are healthy.
- **Cohort Granularity Reconciled:**
  - Evaluated at both `study_accession` (15 studies) and `subcohort_key` (`study_accession_country`, 17 subcohorts: PRJEB6070 split into FRA/DEU and PRJNA389927 split into CAN/USA).
  - Both granularities reported in `reports/cohort_class_distribution.csv` without forcing a split unit.
- **Abundance Semantics Categorization:**
  - (i) "mean signal of marker genes per MSP": **VERIFIED** per MetaGenoPolis publication.
  - (ii) "100 core marker genes": **UNVERIFIED** in local file documentation.
  - (iii) "normalisation applied": **UNVERIFIED** (exact formula unstated in legend).
  - (iv) "whether values are compositional": **UNVERIFIED** (sample sums vary between 0.000067 and 0.000341).
  - Removed unsupported statements claiming log10 or scaling are "mathematically valid" or that data are "not compositional".
- **104 vs 105 Relabeled:**
  - Relabeled as `DOCUMENTED_NONMATERIAL`.
  - Quoted verbatim: Sheet `'legend'`, Cell `C9`: `"104 samples contaminated (experimental contamination between samples during sample processing)"`.
  - Explained as an unexplained raw metadata curation note discrepancy; confirmed non-material under `D-005` (105/105 are in `to_exclude`).
  - Web search on landing page of DOI `10.57745/7IVO3E` did not identify an explicit contamination number; marked `PENDING USER CHECK`.
- **Exclusion Reasons Breakdown (202 Total):**
  - Mutually Exclusive: 97 Only Contamination, 19 Only Pediatric (<18), 28 Only Post-Surgery (`t2`), 50 Only Low QC (read/mapping), 3 Contamination + Pediatric, 5 Contamination + Low QC (Total: 202).
  - 8 samples excluded for multiple reasons.
  - PRJNA531273 drops from 30 to 11 due to 17 contaminated samples and 2 low read depth samples.
  - PRJNA397112 drops from 110 to 74 due to 14 contaminated only, 19 pediatric only, and 3 both contaminated and pediatric.
- **Participant Duplicates:**
  - `reports/participant_duplicates.csv` regenerated with 1 row per sample (92 rows).
  - Composite key `study_accession + "_" + individual_id` is 100% unique across all 2,340 samples except for the 28 longitudinal pairs in `PRJDB4176`.
- **Git Hygiene (Task 9):**
  - `git ls-files` search confirms: zero raw files (`data/raw/`) and zero `.env` files are tracked.
  - Processed matrix `data/processed/analysis_matrix.parquet` was committed in commit `8823401` (7.4 MB). History is preserved without rewriting.
  - Proposed policy `D-014 PROPOSED` added: `data/processed/*.parquet` and `*.csv` are gitignored and tracked via `data/processed_manifest/checksums.json`.

---

### Tests Passed / Failed
- `tests/test_report_consistency.py`: **5 PASSED**, 0 failed
- `tests/test_data_integrity.py`: **8 PASSED**, 0 failed
- `tests/test_environment.py`: **5 PASSED**, 0 failed
- **Total Suite:** **18 PASSED**, 0 failed (100% pass rate in 39.68s)
- `ruff check src/ tests/`: **PASSED** (0 errors)

---

### Unresolved Issues / Blockers
- **Host C-Extension Environment (D-013):** Running `import numpy, scipy, sklearn, pandas, pyarrow; from sklearn.model_selection import StratifiedGroupKFold; import numpy.random; print('ok')` failed with:
  ```text
  ImportError: DLL load failed while importing _stats_pythran: An Application Control policy has blocked this file.
  ```
  Windows 11 Smart App Control (SAC) blocks unsigned `.pyd` DLLs. Safe remediation options recorded in `DECISIONS.md` `D-013` (WSL2, Docker container, or external Linux environment).
- **Near-Duplicate Scan (Task 11):** Blocked on C-extension execution in local host environment. Recorded as a PENDING prerequisite for Prompt 03.
- **Human Review Gate:** Awaiting explicit human review to record "AUDIT ACCEPTED".

---

### Decisions Requiring Review
- `D-005`: Formally converted to **ACCEPTED** with three clinical caveats.
- `D-014`: Recorded as **PROPOSED** for processed data gitignore policy and manifest tracking.

---

### Executed vs. Not Executed
- **Executed:** All items 1 through 9, 10 (ran and recorded failing DLL), 12.
- **Not Executed:** Item 11 (near-duplicate profile correlation scan deferred as a pending prerequisite for Prompt 03 due to SAC blocking SciPy C-extensions).

---

### Next Proposed Phase
- **Prompt 03 — Participant/cohort-aware splits and preprocessing design** (ready to execute upon human review/acceptance and environment selection for ML execution).

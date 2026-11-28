# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 02-R1 (Targeted Corrections to Scientific Data Audit)  
**Status:** PROMPT 02-R1 COMPLETED / D-005 ACCEPTED / AWAITING HUMAN AUDIT ACCEPTANCE  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Scientific data audit and Prompt 02-R1 targeted corrections completed. Decision Record `D-005` is formally **ACCEPTED** with three mandatory caveats. `reports/data_audit_report.md` is strictly generated from data summaries without hand-typed estimates. Reports, exclusion reason breakdowns, participant duplicate tables (single row per sample), and cohort class distributions at dual granularities are verified. Cryptographic manifest for processed data created under proposed policy `D-014`.
- **Python Runtime:** Python 3.13.12 active in `.venv` (`C:\Users\adhya\Documents\CRC-Microbiome-Analyst\.venv\Scripts\python.exe`).
- **Core Library Package:** `crc-analyst` installed in editable mode (`pip install -e .` -> version `0.1.0.dev0`).
- **Raw Data Files Verified (Read-Only in `data/raw/`):**
  - `metadata_2340_CRC_cohort_20240704.xlsx` (513,091 bytes, SHA-256 match, IsReadOnly: True)
  - `species_signal_2340_CRC_cohort_20240322.tsv` (23,411,800 bytes, SHA-256 match, IsReadOnly: True)
  - `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` (745,705 bytes, SHA-256 match, IsReadOnly: True)
- **Processed Data Artifacts (Verified in `data/processed/`):**
  - `data/processed/analysis_matrix.parquet` (7.4 MB, 2,340 samples × 2,543 MSPs, 0 NaN/Inf/negatives, 89.80% zeros).
  - `data/processed/sample_metadata.csv` (603 KB, 2,340 samples, all 34 original columns + `target_binary`, `is_adenoma`, `eligible_primary_proposed`).
  - `data/processed/adenoma_metadata.csv` (52 KB, 211 adenoma records isolated from binary analysis).
  - `data/processed/feature_annotations.csv` (748 KB, 2,543 GTDB r220 annotations aligned to matrix columns).
  - `data/processed_manifest/checksums.json` (SHA-256 hashes of all processed files).
- **Automated Tests:**
  - `tests/test_report_consistency.py`: 5/5 passed.
  - `tests/test_data_integrity.py`: 8/8 passed.
  - Overall test suite: 13 passed in 2.88s.
  - `ruff check src/ tests/`: 100% clean (0 errors).

---

## 2. Completed Work with Evidence

| Task / Item | Evidence / Artifact | Verification Date |
| :--- | :--- | :--- |
| Environment Hardware Audit | `reports/environment_report.md` | 2026-11-28 |
| Raw Data Custody & Checksums | `data/raw_manifest/checksums.json` | 2026-11-28 |
| Directory Skeleton & Package | `src/crc_analyst/` (10 subpackages) + `pyproject.toml` | 2026-11-28 |
| Configuration Loader & Paths | `configs/paths.yaml` + `src/crc_analyst/config.py` (SEED=42) | 2026-11-28 |
| Pinned Requirements | `requirements.txt` + `requirements-dev.txt` | 2026-11-28 |
| Data Audit CLI & Module | `src/crc_analyst/data_audit.py` | 2026-11-28 |
| Data Audit Report | `reports/data_audit_report.md` | 2026-11-28 |
| Data Audit Machine Summary | `reports/data_audit_summary.json` | 2026-11-28 |
| Cohort Class Distribution | `reports/cohort_class_distribution.csv` | 2026-11-28 |
| Participant Duplicates & ID Collisions | `reports/participant_duplicates.csv` | 2026-11-28 |
| Demographic Missingness Audit | `reports/demographic_missingness.csv` | 2026-11-28 |
| Sample Exclusion Cross-Tabulation | `reports/sample_exclusion_report.csv` | 2026-11-28 |
| Audit Figures | `reports/figures/*.png` (4 high-resolution plots) | 2026-11-28 |
| Data Audit Notebook | `notebooks/01_data_audit.ipynb` | 2026-11-28 |
| Data Integrity Test Suite | `tests/test_data_integrity.py` (8 passed) | 2026-11-28 |

---

## 3. Critical Environmental Blocker & User Action Needed

- **Blocker ID:** `D-013` (Windows 11 Smart App Control).
- **Symptom:** Unsigned binary `.pyd` C-extensions installed via standard PyPI wheels (NumPy Random, Pandas, SciPy, Scikit-learn) fail to load at runtime with:
  ```text
  ImportError: DLL load failed while importing ...: An Application Control policy has blocked this file.
  ```
- **Investigation:** Verified via `Win32_DeviceGuard` that `UsermodeCodeIntegrityPolicyEnforcementStatus: 2` (Enforced) and `VerifiedAndReputablePolicyState: 1` (Smart App Control: ON).
- **User Resolution Required:**
  To allow local model training and data analysis (Prompt 02 onwards), the user must:
  1. Open **Windows Security** $\rightarrow$ **App & browser control** $\rightarrow$ **Smart App Control settings**.
  2. Set Smart App Control to **Evaluation** or **Off**.
  *(Alternatively, run the repository inside WSL or a cloud notebook environment).*

---

## 4. Pending Tasks and Near-Term Roadmap

- **Next Phase:** **Prompt 02 — Raw dataset audit, exclusions, annotations, and verified analysis matrix.**
  - Blocked on resolving the local Smart App Control policy or choosing a containerized/WSL execution route.
  - Once unblocked: run `src/crc_analyst/data_audit.py` to cross-tabulate `excluded` vs `to_exclude` and construct `data/processed/analysis_matrix.parquet`.

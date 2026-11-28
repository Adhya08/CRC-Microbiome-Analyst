# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 03A (Kaggle Cloud Training Integration)  
**Status:** PROMPT 03A COMPLETED / D-015 ACCEPTED / READY FOR PROMPT 03 SPLITS REVIEW & CLUSTER EXECUTION  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Kaggle cloud training integration (`Prompt 03A`) is complete and verified. Architectural Decision Record `D-015` is **ACCEPTED**. Scripts for Kaggle CLI authentication check, test-set-excluded dataset staging, kernel pushing, status monitoring, log streaming, and SHA-256 artifact verification are implemented and tested. Standalone kernel `kaggle/training_pipeline.ipynb` includes zero-test verification, 5-fold StratifiedGroupKFold, Model A LogisticRegression, and dual artifact export (Joblib + JSON).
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
  - Overall test suite: 13 passed in 2.88s (18/18 with test_environment).
  - `ruff check src/ tests/ scripts/`: 100% clean (0 errors).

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
| Kaggle CLI Auth Checker | `scripts/check_kaggle_auth.py` | 2026-11-28 |
| Kaggle Dataset Stager (Zero-Test) | `scripts/kaggle_prepare_dataset.py` | 2026-11-28 |
| Kaggle Kernel Push CLI | `scripts/kaggle_push.py` | 2026-11-28 |
| Kaggle Run Monitor & Downloader | `scripts/kaggle_monitor.py` | 2026-11-28 |
| Artifact SHA-256 Verifier | `scripts/verify_artifacts.py` | 2026-11-28 |
| Kaggle Training Kernel & Specs | `kaggle/training_pipeline.ipynb`, `requirements.txt`, `*-metadata.json` | 2026-11-28 |
| Kaggle Subsystem Documentation | `kaggle/README.md` + `docs/KAGGLE_TRAINING_GUIDE.md` | 2026-11-28 |

---

## 3. Environmental Architecture and Resolution Strategy

- **Host Condition (`D-013`):** Windows 11 Smart App Control (SAC) blocks unsigned binary `.pyd` C-extensions (NumPy random, SciPy `_stats_pythran`, Scikit-learn).
- **Approved Resolution Strategy (`D-015`):**
  1. *Host Protection:* Windows security features remain untouched (never degraded or bypassed).
  2. *Cloud Model Training (Prompt 03A, 04, 05, 06):* Kaggle Cloud serves as the remote Linux batch training environment with free 4-core CPU (30 GB RAM, unlimited quota) and Nvidia T4/P100 GPUs (30 hrs/wk).
  3. *Zero Test-Set Leakage:* The data stager (`scripts/kaggle_prepare_dataset.py`) excludes the locked test partition prior to cloud staging.
  4. *Dual Model Export & Pure Python Inference:* Cloud training exports both `.joblib` pipelines and pure-JSON model weights (`model_a_weights.json`, `feature_schema.json`), enabling local Windows runtime inference to operate in pure Python without binary C-extension dependencies.

---

## 4. Pending Tasks and Near-Term Roadmap

- **Immediate Review Gate:** Prompt 02/02-R1 data audit review by user/Claude (`D-005` accepted).
- **Next Phase:** **Prompt 03 — Participant/Cohort-Aware Splits & Preprocessing Design.**
  - Generate StratifiedGroupKFold manifests (`reports/splits/split_manifest.csv`).
  - Lock final test partition with cryptographic SHA-256 lock (`src/crc_analyst/splits/test_lock.py`).
- **Subsequent Training Phases (Prompts 04–06):**
  - Execute via Kaggle CLI automation (`scripts/kaggle_prepare_dataset.py` -> `scripts/kaggle_push.py` -> `scripts/kaggle_monitor.py` -> `scripts/verify_artifacts.py`).

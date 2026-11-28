# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt K00 (Kaggle Execution Protocol, Packaging & Runner — BUILD Mode)  
**Status:** READY TO EXECUTE PROMPT K00 (BUILD) / ADDENDUM RECEIVED / ZERO TEST-SET LEAKAGE ENFORCED  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Kaggle cloud training integration (`Prompt 03A`) is complete and verified. Kaggle Edition Addendum (`docs/source/CRC_Analyst_Kaggle_Addendum.md`) has been formally received and integrated into `TASKS.md` and `DECISIONS.md` (`D-015` ACCEPTED, `D-016` PROPOSED, `D-017` PROPOSED).
- **Kaggle Infrastructure Established:**
  - Active Kaggle User: `adhyakulshreshtha` (authenticated via `C:\Users\adhya\.kaggle\kaggle.json`).
  - Private Dataset: `adhyakulshreshtha/crc-microbiome-training-data` (status: `ready`, contains 2,340 processed development samples equivalent to `full-processed` package).
  - Training Kernel: `adhyakulshreshtha/crc-analyst-model-training` (verified execution, completed in cloud).
  - Cloud Run Nature: The initial 03A cloud execution was strictly an integration and environment verification test; no official models have been accepted or promoted. Official model training is strictly forbidden until Prompt 03-K is completed and the evaluation protocol is approved by Claude.
  - Automated Tooling: Dataset staging, push automation, monitor/log retrieval, and SHA-256 verification scripts are operational.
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

- **Immediate Next Step:** **Prompt K00 — Kaggle Execution Protocol, Packaging & Runner (MODE: BUILD).**
  - Implement `scripts/package_for_kaggle.py` (modes: `code`, `full-processed`, `dev-data`, `test-only`, `artifacts`).
  - Implement `tests/test_packaging.py` validating anti-leakage invariants.
  - Implement `src/crc_analyst/kaggle_runtime.py`, runner template, and smoke-test CLI.
  - Author `docs/KAGGLE_RUNBOOK.md`.
  - Execute Kaggle smoke test and INGEST `kaggle_env.json`.
- **Subsequent Phase:** **Prompt 03-K — Participant/Cohort-Aware Splits on Kaggle.**
  - Prerequisite: K00 INGEST complete; user writes `AUDIT ACCEPTED`.
  - Claude Review Gate: Protocol and splits approved before any model fitting.
- **Strict Prohibition:** NO models may be trained until Prompt 03-K evaluation protocol is formally approved by Claude.

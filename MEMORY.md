# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 03-K (Participant/Cohort-Aware Splits on Kaggle — COMPLETED & INGESTED)  
**Status:** PROMPT 03-K COMPLETED (BUILD + INGEST VERIFIED) / READY FOR CLAUDE REVIEW GATE (D-006)  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Prompt 03-K is **100% COMPLETED** (both BUILD and INGEST modes verified).
- **Split Manifest & Evaluation Protocol Verified on Kaggle:**
  - Kaggle Execution Telemetry: Linux-6.18.55+ (Ubuntu 24.04), Python 3.13.18, Scikit-learn 1.6.1, NumPy 2.1.3, Pytest 8.4.2.
  - In-Container Split Test: `test_splits.py` passed 7/7 tests in 7.74s inside Kaggle Linux container (`reports/kaggle_runs/03/test_splits.log`).
  - Determinism Verified: Consecutive split manifest generations yielded identical SHA-256 (`32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`), confirmed by `determinism_proof.json`.
  - Authoritative Manifest: Landed in `reports/split_manifest.csv` with 1,953 primary eligible samples (1,562 development, 391 locked test).
  - Near-Duplicate Profiles: 10 pairs flagged at cosine similarity $\ge 0.999$; zero identical participant collisions; documented in `reports/near_duplicate_profiles.csv`.
  - Physical Test Separation: Built `crc_analyst_data_dev.zip` via `package_for_kaggle.py --mode dev-data` with all 391 test samples purged.
  - Software Test Lock: Operational in `src/crc_analyst/splits/test_lock.py` and locked in `reports/test_lock.json`.
- **Full Test Suite Status:** 31/31 unit tests passing (`pytest` clean locally).
- **Kaggle Infrastructure & Provenance Verified:**
  - Kaggle Execution Telemetry: Linux-6.18.55+ (Ubuntu 24.04), Python 3.13.18, Scikit-learn 1.6.1, NumPy 2.1.3, Pandas 2.3.3, PyArrow 23.0.1.
  - Runtime Smoke Test (`K00`): Kernel Version 4 executed cleanly on Kaggle; StratifiedGroupKFold verified producing 5 splits; SHA-256 hashes matched `outputs_manifest.json`.
  - Pinned Inference Candidate: Generated `requirements-inference.txt` matching exact Kaggle environment versions.
  - Packaging System: `scripts/package_for_kaggle.py` verified across 5 modes; `tests/test_packaging.py` passed (6/6).
  - Code & Data Packages: `crc_analyst_code.zip` (47,824 B) and `crc_analyst_data_full.zip` (6,652,154 B) built with cryptographic manifests.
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
| Kaggle Multi-Mode Packager | `scripts/package_for_kaggle.py` | 2026-11-28 |
| Packaging Anti-Leakage Tests | `tests/test_packaging.py` (6 passed) | 2026-11-28 |
| Kaggle Ingest Utility | `scripts/ingest_kaggle_run.py` | 2026-11-28 |
| Kaggle Runtime Runner | `src/crc_analyst/kaggle_runtime.py`, `notebooks/kaggle/_runner_template.py` | 2026-11-28 |
| Kaggle Operational Runbook | `docs/KAGGLE_RUNBOOK.md` | 2026-11-28 |
| K00 Smoke Test Execution | `reports/kaggle_runs/K00/` (Kaggle Version 4, COMPLETE) | 2026-11-28 |
| Pinned Inference Requirements | `requirements-inference.txt` (sklearn 1.6.1, numpy 2.1.3, pandas 2.3.3) | 2026-11-28 |

---

## 3. Environmental Architecture and Resolution Strategy

- **Host Condition (`D-013`):** Windows 11 Smart App Control (SAC) blocks unsigned binary `.pyd` C-extensions (NumPy random, SciPy `_stats_pythran`, Scikit-learn).
- **Approved Resolution Strategy (`D-015`):**
  1. *Host Protection:* Windows security features remain untouched (never degraded or bypassed).
  2. *Cloud Model Training (Prompts 03-K through 07-K):* Kaggle Cloud serves as the remote Linux batch training environment with free 4-core CPU (30 GB RAM, unlimited quota) and Nvidia T4/P100 GPUs (30 hrs/wk per `D-016`).
  3. *Zero Test-Set Leakage:* The data packager (`scripts/package_for_kaggle.py --mode dev-data`) strictly purges test partition rows before cloud staging.
  4. *Dual Model Export & Pure Python Inference (`D-017`):* Cloud training exports both `.joblib` pipelines and pure-JSON model weights (`model_a_weights.json`, `feature_schema.json`), enabling local Windows runtime inference to operate in pure Python without binary C-extension dependencies.

---

## 4. Pending Tasks and Near-Term Roadmap

- **Immediate Next Phase:** **Prompt 03-K — Participant/Cohort-Aware Splits on Kaggle (MODE: BUILD).**
  - Implement group-aware split logic (`src/crc_analyst/splits/`).
  - Implement evaluation protocol options draft (`reports/evaluation_protocol.md`) analyzing cohort granularity and India cohorts.
  - Implement near-duplicate profile scan.
  - Author Kaggle runner script `notebooks/kaggle/run_03_splits.py`.
  - Package `code` and `full-processed` datasets for Prompt 03-K execution.
- **Claude Review Gate (Post-03-K):** Formal review and acceptance of evaluation protocol before any model fitting begins.
- **Strict Prohibition:** NO models may be trained until Prompt 03-K evaluation protocol is formally approved by Claude.

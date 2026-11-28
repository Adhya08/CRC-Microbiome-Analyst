# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 04-K (Baseline Model A on Kaggle — COMPLETED & INGESTED)  
**Status:** PROMPT 04-K COMPLETED (BUILD, RUN, INGEST VERIFIED) / READY FOR PROMPT 05-K (MODEL B)  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Prompt 04-K is **100% COMPLETED** (BUILD, RUN, and INGEST modes verified).
- **Model A Baseline Established on Kaggle (CPU):**
  - Remote Execution Telemetry: Linux-6.18.55+ (Ubuntu 24.04), Python 3.13.18, Scikit-learn 1.6.1, NumPy 2.1.3, Pandas 2.3.3, Pytest 8.4.2.
  - Overall Pooled 5-Fold Cross-Validation Metrics:
    - **ROC-AUC:** **0.7222** (vs. Dummy MF: 0.5000, Dummy Strat: 0.4950)
    - **Average Precision (PR-AUC):** **0.7113** (vs. Dummy MF: 0.4654)
    - **Brier Score:** **0.2591**
    - **Sensitivity (Recall at 0.50):** **0.6314** (459 / 727 CRC detected)
    - **Specificity (at 0.50):** **0.6934** (579 / 835 Healthy correctly identified)
    - **Precision:** **0.6420**
    - **F1 Score:** **0.6366**
    - **Sensitivity at 90% Specificity Operating Point:** **0.3783**
  - Label Permutation Sanity Test: Collapsed to **0.4756** ROC-AUC, confirming absence of feature leakage and genuine biological signal.
  - Bit-for-bit Determinism Verified: Two independent Kaggle training runs produced identical ROC-AUC (0.7222) and Brier score (0.2591), recorded in `reports/dev/model_a_determinism_proof.json`.
  - In-Container Pytest: `test_model_a.py` passed 4/4 tests in 1.41s (`reports/dev/test_model_a.log`).
  - Serialized Artifacts Landed: `models/dev/model_a_dev.joblib` (52,784 bytes, SHA-256: `33c7506fb35039f8...`), `reports/dev/model_a_cv_metrics.csv`, `reports/dev/model_a_config.json`.
- **Test Set Protection Intact:**
  - `reports/test_lock.json` remains strictly locked (`locked: true`, 0 unlock entries).
  - Physical test rows remain entirely absent from development training bundles (`crc_analyst_data_dev.zip`).
- **Full Test Suite Status:** **35/35 unit tests passing** cleanly across local test suites.
- **Python Runtime:** Python 3.13.12 active in `.venv` (`C:\Users\adhya\Documents\CRC-Microbiome-Analyst\.venv\Scripts\python.exe`).
- **Core Library Package:** `crc-analyst` installed in editable mode (`pip install -e .` -> version `0.1.0.dev0`).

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
| Data Integrity Test Suite | `tests/test_data_integrity.py` (8 passed) | 2026-11-28 |
| Kaggle CLI Auth Checker | `scripts/check_kaggle_auth.py` | 2026-11-28 |
| Kaggle Dataset Stager (Zero-Test) | `scripts/kaggle_prepare_dataset.py` | 2026-11-28 |
| Kaggle Kernel Push CLI | `scripts/kaggle_push.py` | 2026-11-28 |
| Kaggle Run Monitor & Downloader | `scripts/kaggle_monitor.py` | 2026-11-28 |
| Artifact SHA-256 Verifier | `scripts/verify_artifacts.py` | 2026-11-28 |
| Kaggle Multi-Mode Packager | `scripts/package_for_kaggle.py` | 2026-11-28 |
| Packaging Anti-Leakage Tests | `tests/test_packaging.py` (6 passed) | 2026-11-28 |
| Kaggle Ingest Utility | `scripts/ingest_kaggle_run.py` | 2026-11-28 |
| K00 Smoke Test Execution | `reports/kaggle_runs/K00/` (Kaggle Version 4, COMPLETE) | 2026-11-28 |
| Group-Aware Splits (Prompt 03-K) | `reports/split_manifest.csv` (1,953 samples, SHA-256 verified) | 2026-11-28 |
| Untouched Test Lock | `reports/test_lock.json` (`locked: true`, 0 unlocks) | 2026-11-28 |
| Baseline Model A Pipeline | `src/crc_analyst/models/model_a.py` | 2026-11-28 |
| Model A Safe Data Loader | `src/crc_analyst/models/data.py` | 2026-11-28 |
| Model A Training Engine | `src/crc_analyst/models/train_model_a.py` | 2026-11-28 |
| Model A Unit Tests | `tests/test_model_a.py` (4 passed) | 2026-11-28 |
| Model A Kaggle Run (Prompt 04-K) | `reports/kaggle_runs/04/` (Kernel Version 8, COMPLETE) | 2026-11-28 |
| Model A Serialized Artifact | `models/dev/model_a_dev.joblib` (52,784 B, SHA-256 verified) | 2026-11-28 |
| Model A CV Metrics & Proof | `reports/dev/model_a_cv_metrics.csv`, `determinism_proof.json` | 2026-11-28 |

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

- **Immediate Next Phase:** **Prompt 05-K — Model B & Comparators on Kaggle (CPU/GPU).**
  - Implement tree ensembles (Random Forest / LightGBM) with complete-case demographic handling.
  - Author `src/crc_analyst/models/model_b.py`, `src/crc_analyst/models/train_model_b.py`, and `tests/test_model_b.py`.
  - Author Kaggle runner `kaggle/run_05_model_b.ipynb`.
  - Push kernel to Kaggle, monitor execution, and ingest out-of-fold metrics.
  - Head-to-head comparison: Model A vs Model B (ROC-AUC, AP, Brier, Sens@90%Spec) and model selection recommendation.

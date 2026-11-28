# Project Memory and Living State — MEMORY.md

**Document ID:** MEM-001  
**Project:** CRC Analyst  
**Current Phase:** Prompt 06-K Stage B (Locked Final Test Partition Evaluation — COMPLETED & VERIFIED)  
**Status:** PROMPT 06-K COMPLETED / READY FOR PROMPT 07-K (EXPLAINABLE AI & EVIDENCE)  
**Last Verified:** 2026-11-28  

---

## 1. Current Verified Project State

- **Implementation Status:** Prompt 06-K is **100% COMPLETED** (Stage A Freeze & Stage B Final Test Unlock executed on Kaggle).
- **Stage A (Freeze & Calibration) Established:**
  - Sigmoid (Platt) calibration selected: Brier score reduced from **0.2591** to **0.2106**; ECE reduced to **0.0918**.
  - Optimal decision threshold locked at **0.475** (maximizes Youden J: **0.4068**; Sens: 0.6080, Spec: 0.7988).
  - Abstention band locked at `[0.425, 0.525]` (Inconclusive rate: 31.6%, Answered accuracy: 75.0%).
  - Final model pipeline frozen in `models/dev/final_model_pipeline.joblib` and `configs/final_model_lock.yaml`.
  - Tagged `pre-final-test-lock`.
- **Stage B (Final Test Evaluation) Measured on Untouched Test Partition ($N=391$):**
  - Remote Execution Telemetry: Linux-6.18.55+, Python 3.13.18, Kaggle CPU Container (Version 13).
  - Single authorized unlock event recorded in `reports/test_lock.json`.
  - **Measured Test Metrics (Locked Threshold = 0.475):**
    - **ROC-AUC:** **0.6935** (95% CI: [0.6353, 0.7446])
    - **Average Precision (AP):** **0.6330** (95% CI: [0.5742, 0.7063]) vs baseline 43.5%
    - **Trapezoidal PR-AUC:** **0.6284**
    - **Calibrated Brier Score:** **0.2193** (95% CI: [0.2076, 0.2322])
    - **Expected Calibration Error (ECE):** **0.1584**
    - **Sensitivity:** **0.5647** (96 / 170 true CRC positives)
    - **Specificity:** **0.7738** (171 / 221 true controls)
    - **Precision:** **0.6575** | **F1 Score:** **0.6076**
    - **Sensitivity @ 90% Specificity:** **0.3118**
    - **Abstention Band `[0.425, 0.525]`:** Inconclusive rate = **25.06%** (98/391 samples), Answered Accuracy = **70.65%**, Answered Specificity = **81.21%**, Answered Sensitivity = **57.03%**.
- **Cryptographically Verified Final Artifacts:**
  - Production Model: `models/final/final_model_pipeline.joblib` (SHA-256: `efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5`)
  - Feature Schema Contract: `models/final/feature_schema.json` (SHA-256: `ad9e68ef332bca574578b88dff50c4bb7c4e519e5d4cb5f4be8a8818a7a2fa9e`)
  - Artifact Manifest: `models/final/artifact_manifest.json`
  - De-identified Test Predictions: `reports/final_predictions_deidentified.csv`
  - Evaluation Report: `reports/final_evaluation_report.md`
- **Parallel Track Enabled:**
  - `prompt2.md` created at repository root containing full specifications for Prompts 08–13 (Inference Engine, Symptom Guidance, Deterministic Agent, Clinical Report, Hybrid Assistant, Streamlit UI) for parallel model execution.
- **Full Test Suite Status:** **42/42 unit tests passing** cleanly (`.venv\Scripts\python.exe -m pytest -v tests/`).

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

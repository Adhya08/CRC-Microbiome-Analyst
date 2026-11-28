# Kaggle Cloud Training Execution Guide — Prompts 04–06

**Document ID:** GD-KAG-001  
**Project:** CRC Analyst  
**Authority:** Architectural Decision Record `D-015`  
**Status:** ACTIVE  
**Last Verified:** 2026-11-28  

---

## 1. Overview & Architectural Purpose

Due to Windows 11 Smart App Control (SAC) blocking unsigned binary C-extensions (`.pyd`) from standard PyPI packages on the local host (`D-013`), Kaggle Cloud serves as an official, remote Linux batch execution environment (`D-015`).

### Key Benefits:
- **Zero OS Security Compromise:** Windows Smart App Control and Defender Application Control policies remain strictly untouched.
- **Generous Compute:** Free 4-core CPU, 30 GB RAM (unlimited runtime quota, 0 GPU hours consumed) for standard Scikit-learn models; optional Nvidia T4/P100 GPUs (30 hours/week) for gradient-boosted tree comparators (XGBoost).
- **Exact Scientific Reproducibility:** Fixed random seeds (`GLOBAL_SEED=42`), identical group-aware splits, and automated cryptographic SHA-256 artifact verification.
- **SAC-Immune Local Inference:** Cloud kernels export dual artifacts: standard Scikit-learn `.joblib` pipelines AND pure-JSON model weights and feature schemas (`model_a_weights.json`, `feature_schema.json`). Local inference on Windows 11 runs in pure Python without requiring native compiled extensions.

---

## 2. Authentication Pre-Flight Check

Before initiating any cloud operation, verify that the Kaggle CLI is authenticated:

```powershell
python scripts/check_kaggle_auth.py
```

### Setting Up Credentials:
If authentication returns `False`:
1. Log in to [Kaggle](https://www.kaggle.com/) and navigate to **Account** $\rightarrow$ **Settings** $\rightarrow$ **API**.
2. Click **Create New Token** to download `kaggle.json`.
3. Place `kaggle.json` in `C:\Users\<username>\.kaggle\kaggle.json` and ensure restricted file permissions:
   ```powershell
   icacls "$HOME\.kaggle\kaggle.json" /inheritance:r /grant:r "$($env:USERNAME):(R)"
   ```
   *Alternatively, set environment variables:*
   ```powershell
   $env:KAGGLE_USERNAME = "your_kaggle_username"
   $env:KAGGLE_KEY = "your_kaggle_api_key"
   ```
4. Re-run `python scripts/check_kaggle_auth.py` to confirm `Authentication Valid: True`.

---

## 3. Workflow for Prompt 04: Baseline Model A

Model A trains a regularised logistic regression model on microbiome relative abundance features only, using development folds (5-fold StratifiedGroupKFold preserving participant/cohort boundaries).

### Step 1: Stage the Approved Training Data (Zero-Test Enforcement)
The dataset stager copies `sample_metadata.csv`, `analysis_matrix.parquet`, and `feature_annotations.csv`, while **strictly excluding** all samples flagged as `split == 'test'`:

```powershell
python scripts/kaggle_prepare_dataset.py
```
*Output: Staged in `kaggle/staging/` with SHA-256 `staging_manifest.json`.*

### Step 2: Push Dataset & Training Kernel to Kaggle
Push the private dataset and standalone training kernel with explicit confirmation:

```powershell
python scripts/kaggle_push.py --all --confirm
```

### Step 3: Monitor Execution Status & Logs
Check kernel run status and inspect training logs:

```powershell
# Check status (queued / running / complete)
python scripts/kaggle_monitor.py --status

# Stream live execution logs
python scripts/kaggle_monitor.py --logs
```

### Step 4: Download Model Artifacts & Metrics
Once status reports `complete`:

```powershell
python scripts/kaggle_monitor.py --download --dest reports/kaggle_runs/model_a/
```

### Step 5: Verify Artifact Integrity
Verify all downloaded files against the cloud-generated SHA-256 manifest:

```powershell
python scripts/verify_artifacts.py --manifest reports/kaggle_runs/model_a/training_manifest.json --dir reports/kaggle_runs/model_a/
```

### Step 6: Ingest Verified Models
Copy the verified outputs into the project tree:
- Model pipeline: `models/dev/model_a_pipeline.joblib`
- Pure-JSON weights: `models/dev/model_a_weights.json`
- Feature schema: `models/dev/feature_schema.json`
- CV metrics: `reports/model_a_cv_metrics.json`

---

## 4. Workflow for Prompt 05: Model B & Comparators

Model B adds supported demographic features (age, gender, BMI where available) and compares performance against optional non-linear models (e.g., XGBoost on GPU).

### Execution Steps:
1. Update `kaggle/kernel-metadata.json` if GPU is required:
   ```json
   "enable_gpu": "true"
   ```
2. Enable Model B and comparator training cells in `kaggle/training_pipeline.ipynb`.
3. Push kernel:
   ```powershell
   python scripts/kaggle_push.py --kernel-only --confirm
   ```
4. Monitor and download outputs:
   ```powershell
   python scripts/kaggle_monitor.py --download --dest reports/kaggle_runs/model_b/
   python scripts/verify_artifacts.py --manifest reports/kaggle_runs/model_b/training_manifest.json --dir reports/kaggle_runs/model_b/
   ```

---

## 5. Workflow for Prompt 06: Calibration & Stage A Lock

In Prompt 06, temperature scaling / Platt scaling is fitted on validation folds, decision thresholds are tuned, and the final model configuration is frozen.

### Safeguard Protocol:
1. **Stage A (Freeze):** Compute calibration parameters and write `configs/final_model_lock.yaml`.
2. **Review Gate:** The agent STOPS and waits for explicit human command: `"PROCEED TO FINAL TEST"`.
3. **Stage B (Final Test Unlock):** If and only if explicit authorization is given, the locked test partition is evaluated locally or in a single locked cloud run.

---

## 6. Scientific Safeguards Summary

| Rule | Enforcement Mechanism |
| :--- | :--- |
| **No Test Peeking** | `scripts/kaggle_prepare_dataset.py` drops `test` split before upload. |
| **Private Data** | `dataset-metadata.json` enforces `"isPrivate": true`. |
| **Participant Independence** | Grouped by `participant_id` in 5-fold StratifiedGroupKFold. |
| **Integrity Verification** | `scripts/verify_artifacts.py` checks SHA-256 hashes against `training_manifest.json`. |
| **No Secret Exposure** | Credentials never logged, committed, or transmitted. |

# Kaggle Cloud Training Integration — CRC Analyst

**Subsystem:** Remote Machine Learning Training Environment  
**Target:** Kaggle Kernels (Docker Linux, Python 3.10 / 3.11 / 3.12)  
**Status:** READY FOR CLOUD EXECUTION  
**Last Updated:** 2026-11-28  

---

## 1. Purpose and Architecture

Kaggle provides an optional cloud execution environment to train machine learning models for CRC Analyst without triggering host-level operating system security barriers (such as Windows 11 Smart App Control blocking local unsigned `.pyd` C-extensions, documented in ADR `D-013`).

### Core Design Principles:
1. **Zero Secret Leakage:** Kaggle credentials (`kaggle.json` or `KAGGLE_API_TOKEN`) remain in user home directories (`%USERPROFILE%\.kaggle\`) or shell environment variables. They are never committed to git.
2. **Untouched Test Partition:** The locked final test partition (`split == 'test'`) is **NEVER** uploaded to Kaggle. Only development folds (`train` and `val`) are uploaded in the private dataset bundle.
3. **Exact Reproducibility:** Kaggle does not generate independent random splits. The notebook ingests the exact `split_manifest.csv` generated locally in Prompt 03.
4. **Hardware Selection:**
   - **CPU (Default):** Standard Scikit-learn models (Model A: L1/L2 Regularised Logistic Regression, Model B) train in < 15 seconds on Kaggle's 4-core CPU. CPU execution consumes **0 GPU quota**.
   - **GPU (Optional):** Enabled only for non-linear tree comparators (e.g. XGBoost with `tree_method='hist'`, `device='cuda'`) when explicitly requested.
5. **Cross-Platform Artifact Export (Dual Serialization):**
   - Saves standard Scikit-learn `pipeline.joblib`.
   - Also exports pure-JSON model weights and feature schemas (`feature_schema.json`, `model_weights.json`) so inference on Windows runs cleanly in pure Python with zero C-extension dependencies!

---

## 2. Remote Workflow Commands

### Step 1: Check Authentication
```powershell
python scripts/check_kaggle_auth.py
```

### Step 2: Stage Private Development Dataset (No Test Data)
```powershell
python scripts/kaggle_prepare_dataset.py
```

### Step 3: Push Private Dataset to Kaggle
```powershell
python scripts/kaggle_push.py --type dataset
```

### Step 4: Submit Training Kernel
```powershell
python scripts/kaggle_push.py --type kernel
```

### Step 5: Monitor Execution & Retrieve Outputs
```powershell
# Check live kernel status
python scripts/kaggle_monitor.py --action status

# View live execution logs
python scripts/kaggle_monitor.py --action logs

# Download trained models and evaluation reports
python scripts/kaggle_monitor.py --action download

# Verify SHA-256 hashes of downloaded artifacts
python scripts/verify_artifacts.py
```

---

## 3. Directory Layout

```text
kaggle/
├── dataset-metadata.json      # Private dataset configuration
├── kernel-metadata.json       # Notebook execution configuration
├── requirements.txt           # Cloud package dependencies
├── README.md                  # Workflow and security instructions
└── training_pipeline.ipynb    # Standalone, deterministic training kernel
```

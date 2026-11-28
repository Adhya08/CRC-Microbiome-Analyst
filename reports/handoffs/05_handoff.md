# Phase Handoff: Prompt 05-K — Model B and Controlled Comparison on Kaggle

**Phase:** Prompt 05-K (Kaggle Cloud Execution — BUILD and INGEST Modes)  
**Date:** 2026-11-28  
**Status:** COMPLETE & VERIFIED  
**Claude Review Gate Status:** SUBMITTED FOR CLAUDE REVIEW (Decision D-018: Model Selection)  

---

### Commands Executed Locally and Exit Status:
1. `python scripts/package_for_kaggle.py --mode code` — Exit code: 0 (`crc_analyst_code.zip` 105,150 bytes, SHA-256: `6d116300...`)
2. `python scripts/build_kaggle_notebook_05.py` — Exit code: 0 (`kaggle/run_05_model_b.ipynb` 151,540 bytes)
3. `python scripts/kaggle_push.py --type kernel --confirm` — Exit code: 0 (Kernel Version 9 pushed)
4. `python scripts/kaggle_monitor.py --status` — Exit code: 0 (`KernelWorkerStatus.COMPLETE`)
5. `python scripts/kaggle_monitor.py --download --dest reports/kaggle_runs/05` — Exit code: 0
6. `python scripts/ingest_kaggle_run.py --phase 05` — Exit code: 0 (6/6 files passed SHA-256 verification)
7. `.venv\Scripts\pytest.exe -v tests/test_model_b.py` — Exit code: 0 (3/3 unit tests passing)

---

### Kaggle Runs Referenced:
- **Kernel:** `adhyakulshreshtha/crc-analyst-model-training` (Version 9)
- **Status:** `KernelWorkerStatus.COMPLETE`
- **Container Environment:** Python 3.13.18, Linux-6.18.55+-x86_64, Scikit-learn 1.6.1, NumPy 2.1.3, Pandas 2.3.3, Pytest 8.4.2
- **Hash-Verified:** YES (Cryptographic SHA-256 verified against `outputs_manifest.json`)
- **Execution Log:** `reports/kaggle_runs/05/crc-analyst-model-training.log` and `reports/kaggle_runs/05/test_model_b.log`

---

### Files Created/Changed:
- `src/crc_analyst/models/model_b.py`: Scikit-Learn `ColumnTransformer` pipeline joining 2,543 MSP abundance features with audited demographics (`age`, `gender_num`, `bmi`), Demographics-Only baseline pipeline, and Random Forest comparator.
- `src/crc_analyst/models/data.py`: Added `load_development_dataset_with_demographics` extracting audited demographics and preserving metadata (`study_accession`, `country`).
- `src/crc_analyst/models/train_model_b.py`: Controlled comparison engine evaluating Model A, Model B, Demographics-Only, and Random Forest on identical cross-validation folds across both full and matched complete-case subsets.
- `tests/test_model_b.py`: 3 unit tests verifying ColumnTransformer pipeline execution, Demographics-Only missingness handling, and Random Forest probability computation.
- `scripts/build_kaggle_notebook_05.py`: Kaggle runner notebook generator creating `kaggle/run_05_model_b.ipynb`.
- `reports/model_selection.md`: Formal model selection report with matched-case analysis, demographic confounding audit, and recommendation.
- `models/dev/model_b_dev.joblib`: Serialized Model B pipeline fitted on all 1,562 development samples.
- `reports/dev/model_comparison.csv` & `reports/kaggle_runs/05/model_comparison.csv`: Out-of-fold performance across all evaluated models.
- `reports/dev/model_b_config.json`: Hyperparameters, sample sizes, and model selection rule outcome.
- `reports/dev/model_b_determinism_proof.json`: Bit-for-bit determinism proof across consecutive Kaggle runs.
- `reports/dev/test_model_b.log`: In-container Pytest log (3/3 passed in 1.58s).
- `DECISIONS.md`: Added `D-018` (PROPOSED: Model Selection of Model A over Model B).

---

### Observed Results (Not Estimates):
- **Full Development Set (N = 1,562 samples):**
  - **Model A (Baseline):** ROC-AUC = **0.7222**, AP = 0.7113, Brier = 0.2591, Sensitivity = 0.6314, Specificity = 0.6934
  - **Model B (Microbiome + Imputed Demographics):** ROC-AUC = **0.7356**, AP = 0.7205, Brier = 0.2488, Sensitivity = 0.6534, Specificity = 0.7018
  - **Demographics Only (Age, Gender, BMI):** ROC-AUC = **0.6128**, AP = 0.5580, Brier = 0.2382, Sensitivity = 0.6396, Specificity = 0.5222
  - **Random Forest (Comparator):** ROC-AUC = **0.8438**, AP = 0.8425, Brier = 0.1728, Sensitivity = 0.6713, Specificity = 0.8587
  - **Dummy (Most Frequent):** ROC-AUC = **0.5000**, AP = 0.4654
- **Matched Complete-Case Analysis (N = 1,377 samples):**
  - **Model A (Matched):** ROC-AUC = **0.7368**, AP = 0.7240, Brier = 0.2481
  - **Model B (Matched):** ROC-AUC = **0.7406**, AP = 0.7234, Brier = 0.2474 (Delta ROC-AUC = **+0.0038**)
  - **Demographics Only (Matched):** ROC-AUC = **0.6217**, AP = 0.5550
- **Determinism Verification:**
  - Run 1 vs Run 2 Model B Full ROC-AUC: 0.7356 == 0.7356
  - Run 1 vs Run 2 Model B Complete-Case ROC-AUC: 0.7406 == 0.7406
  - Selection Decision: Bit-for-bit identical across runs (`reports/kaggle_runs/05/determinism_proof.json`).
- **Test Set Protection:**
  - `reports/test_lock.json` remains strictly locked (`locked: true`, 0 unlock entries).
  - Physical test rows remain entirely absent from development training bundles.

---

### Tests Passed/Failed:
- **Kaggle In-Container Pytest:** 3/3 PASSED (`test_model_b.py`) in 1.58s.
- **Local Host Pytest:** 38/38 PASSED across full repository test suite (`test_data_integrity.py`, `test_environment.py`, `test_packaging.py`, `test_report_consistency.py`, `test_splits.py`, `test_model_a.py`, `test_model_b.py`).
- **Failed Tests:** 0.

---

### Gate Status:
- Model B and comparators evaluated on identical folds: PASS.
- Matched complete-case comparison performed: PASS.
- Demographic confounding and missingness shortcut analysed: PASS.
- Pre-stated selection rule evaluated and documented in `reports/model_selection.md`: PASS.
- Outputs hash-verified and ingested: PASS.

---

### Decisions Requiring Review:
- **Decision D-018 (PROPOSED):** Model Selection for Clinical Deployment. Recommends selecting **Model A** (Microbiome L1 Logistic Regression) for locked calibration and test evaluation in Prompt 06-K.

---

### Executed vs. Not Executed:
- **Executed:**
  - Complete-case and full development set comparative training on Kaggle CPU container.
  - Model A, Model B, Demographics-Only, Random Forest, and Dummy baselines evaluated across 5 folds.
  - Cryptographic verification and ingestion of Phase 05 outputs.
  - Model selection report authored (`reports/model_selection.md`).
- **Not Executed:**
  - Final test partition evaluation (strictly prohibited until Prompt 06 Stage B).

---

### Next Proposed Phase:
- **Prompt 06-K — Calibration, Lock & Locked Final Evaluation (Stage A)**: Fit probability calibrator on validation folds, lock configuration in `configs/final_model_lock.yaml`, generate lock hash, tag repository, and stop for human confirmation.

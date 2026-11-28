# Phase 06-K Stage B Handoff — Locked Final Test Partition Evaluation

**Phase:** Prompt 06-K Stage B (MODE: INGEST-B complete)  
**Timestamp:** 2026-11-28T22:35:00+05:30  
**Status:** COMPLETE, VERIFIED, AND CRYPTOGRAPHICALLY FROZEN  

---

### Commands Executed Locally and Exit Status
1. `python scripts/package_for_kaggle.py --mode test-only --i-confirm-final-test` — Exit: 0
2. `python scripts/build_kaggle_notebook_06b.py` — Exit: 0 (Built 391 KB runner notebook)
3. `python scripts/kaggle_push.py --type kernel --confirm` — Exit: 0 (Pushed Kernel Version 13)
4. `python scripts/kaggle_monitor.py --status` — Exit: 0 (Kernel status: COMPLETE)
5. `.venv\Scripts\kaggle.exe kernels output ...` — Exit: 0 (All 11 output files downloaded)
6. `python scripts/ingest_stage_b.py` — Exit: 0 (All 13 artifact SHA-256 hashes cryptographically verified)
7. `pytest -v tests/test_final_eval.py` — Exit: 0 (2/2 tests passed)

---

### Kaggle Runs Referenced
- **Kaggle Kernel:** `adhyakulshreshtha/crc-analyst-model-training` (Version 13, COMPLETE)
- **Executed Notebook / Log:** `reports/kaggle_runs/06B/crc-analyst-model-training.log`
- **Hash-Verified:** YES (All 13 artifacts verified against `outputs_manifest.json`)
- **Kaggle Environment:** Python 3.13.18, Linux-6.18.55+-x86_64, Kaggle CPU Container

---

### Files Created / Changed
- `src/crc_analyst/models/eval_final_test.py` (Final evaluation script)
- `tests/test_final_eval.py` (Unit tests for lock verification and test evaluation)
- `scripts/build_kaggle_notebook_06b.py` (Lightweight Kaggle runner builder)
- `kaggle/run_06b_final_eval.ipynb` (Executed notebook)
- `models/final/final_model_pipeline.joblib` (Production calibrated model artifact)
- `models/final/feature_schema.json` (Ordered 2,543 MSP feature schema contract)
- `models/final/artifact_manifest.json` (SHA-256 artifact manifest)
- `reports/final_metrics.json` (Comprehensive test metrics & bootstrap CIs)
- `reports/final_predictions_deidentified.csv` (391 de-identified patient test predictions)
- `reports/final_evaluation_report.md` (Formal final evaluation report)
- `reports/test_lock.json` (Audit log with exactly 1 unlock event)
- `reports/figures/roc_curve.png`, `pr_curve.png`, `calibration_curve.png`, `confusion_matrix.png`
- `MODEL_CARD.md` (Updated with measured values only)
- `prompt2.md` (Comprehensive frontend & backend prompt pack for parallel development)

---

### Observed Results (Unvarnished Measured Test Set Values)
- **Test Samples:** 391 ($N_{CRC}=170$, $N_{Control}=221$)
- **Operating Decision Threshold:** `0.475` (Frozen from Stage A)
- **ROC-AUC:** **0.6935** (95% CI: [0.6353, 0.7446])
- **Average Precision (AP):** **0.6330** (95% CI: [0.5742, 0.7063]) vs baseline 43.5%
- **Trapezoidal PR-AUC:** **0.6284**
- **Calibrated Brier Score:** **0.2193** (95% CI: [0.2076, 0.2322])
- **Expected Calibration Error (ECE):** **0.1584**
- **Sensitivity:** **0.5647** (96/170 true positives)
- **Specificity:** **0.7738** (171/221 true negatives)
- **Precision:** **0.6575**
- **F1 Score:** **0.6076**
- **Sensitivity @ 90% Specificity:** **0.3118**
- **Abstention Band `[0.425, 0.525]`:**
  - Inconclusive Rate: **25.06%** (98/391 samples)
  - Answered Sample Accuracy: **70.65%**
  - Answered Sample Sensitivity: **57.03%**
  - Answered Sample Specificity: **81.21%**

---

### Gate Status
- **Test Set Separation:** PASS (Untouched until Stage B go-ahead).
- **Single Unlock Event:** PASS (Audited in `reports/test_lock.json`).
- **Reproducibility & Hashes:** PASS (All SHA-256 hashes matched manifest).
- **Zero Retuning on Test Set:** PASS (Frozen weights and threshold applied as-is).

---

### Next Proposed Phase
- **Prompt 07-K:** Explainability, SHAP feature attribution, GTDB taxonomic lineage mapping, and model evidence index.

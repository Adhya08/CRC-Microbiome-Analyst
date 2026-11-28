# Phase 06-K Stage A Handoff — Probability Calibration, Decision Thresholds & Final Model Lock

**Phase:** Prompt 06-K Stage A (MODE: INGEST-A complete)  
**Timestamp:** 2026-11-28T22:04:00+05:30  
**Status:** PASSED AND FROZEN  

---

### Commands Executed Locally and Exit Status
1. `python scripts/build_kaggle_notebook_06a.py` — Exit: 0
2. `python scripts/kaggle_push.py --slug crc-analyst-model-training --notebook kaggle/run_06a_calibration.ipynb` — Exit: 0 (Kaggle Version 10 pushed)
3. `python scripts/kaggle_monitor.py --kernel adhyakulshreshtha/crc-analyst-model-training` — Exit: 0 (Status: COMPLETE)
4. `python scripts/ingest_kaggle_run.py --phase 06A` — Exit: 0 (All 6 artifacts verified against outputs_manifest.json)
5. `pytest -v tests/` — Exit: 0 (40/40 tests passed)

---

### Kaggle Runs Referenced
- **Executed Notebook:** `reports/kaggle_runs/06A/run_06a_calibration.ipynb`
- **Kaggle Kernel:** `adhyakulshreshtha/crc-analyst-model-training` (Version 10)
- **Hash-Verified:** YES (All 6 artifacts in `reports/kaggle_runs/06A/outputs_manifest.json` passed SHA-256 verification)
- **Kaggle Environment:** Python 3.10.13, scikit-learn 1.2.2, pandas 2.1.4, numpy 1.26.4

---

### Files Created / Changed
- `src/crc_analyst/models/calibration.py` (Calibration comparison, Youden J optimization, abstention band computation)
- `tests/test_calibration.py` (Unit tests for Youden J and calibration metrics)
- `scripts/build_kaggle_notebook_06a.py` (Kaggle runner notebook generator for Stage A)
- `kaggle/run_06a_calibration.ipynb` (Executed notebook)
- `configs/final_model_lock.yaml` (Cryptographically frozen model configuration and artifact hashes)
- `models/dev/final_model_pipeline.joblib` (Final fitted model pipeline trained on all 1,562 development samples)
- `reports/final_lock_summary.md` (Stage A summary documentation)
- `reports/dev/stage_a_determinism_proof.json` (Bit-for-bit reproducibility proof)
- `reports/dev/test_calibration.log` (In-container pytest log)

---

### Observed Results (Measured, Not Estimated)
- **Calibration Method Evaluation (5-fold Development CV):**
  - Uncalibrated: Brier = **0.2591**, ECE = **0.1725**
  - Sigmoid (Platt) Calibration: Brier = **0.2106**, ECE = **0.0918** (*SELECTED BEST*)
  - Isotonic Calibration: Brier = **0.2051**, ECE = **0.0774**
- **Optimal Decision Threshold:** `0.475` (Maximizes Youden's J = `0.4068`; Sensitivity = `0.6080`, Specificity = `0.7988`)
- **Abstention Band:** `[0.425, 0.525]` (Inconclusive Rate = `31.6%`, Answered Accuracy = `75.0%`)
- **Final Model Pipeline Fitted:** Sparse L1-penalized logistic regression + Platt CalibratedClassifierCV on all $N=1,562$ development samples.
- **SHA-256 Hashes:**
  - `models/dev/final_model_pipeline.joblib`: `6017f244f5df045cf260c5e7444bc258a931d68b15928a31b6cd74c8f37f0ef3`
  - `configs/final_model_lock.yaml`: `cb6b23d9a18fa69d41ea9a7384a30e84cba36b95c3789436ca5a165b508316c0`

---

### Tests Passed / Failed
- **Local Unit Tests:** 40/40 passed (`pytest -v tests/`).
- **Kaggle In-Container Tests:** 2/2 passed (`reports/kaggle_runs/06A/test_calibration.log`).

---

### Gate Status
- **Test Set Separation:** PASS (`reports/test_lock.json` strictly maintained `locked: true`, 0 unlock entries).
- **Reproducibility:** PASS (Determinism verified bit-for-bit identical across runs).
- **Stage A Mandatory Stop:** PASSED (Lock file landed, human authorization requested and received).

---

### Next Proposed Phase
- **Prompt 06-K Stage B:** Locked final evaluation on the 391 test partition samples using Kaggle execution.

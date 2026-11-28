# Phase Handoff: Prompt 03-K — Participant/Cohort-Aware Splits on Kaggle

**Phase:** Prompt 03-K (Kaggle Cloud Execution — BUILD and INGEST Modes)  
**Date:** 2026-11-28  
**Status:** COMPLETE & VERIFIED  
**Claude Review Gate Status:** SUBMITTED FOR CLAUDE REVIEW (Decision D-006)  

---

### Commands Executed Locally and Exit Status:
1. `python scripts/package_for_kaggle.py --mode code` — Exit code: 0
2. `python scripts/build_kaggle_notebook_03.py` — Exit code: 0
3. `python scripts/kaggle_push.py --type kernel --confirm` — Exit code: 0 (Version 6 pushed)
4. `python scripts/kaggle_monitor.py --status` — Exit code: 0 (`KernelWorkerStatus.COMPLETE`)
5. `.venv\Scripts\kaggle.exe kernels output adhyakulshreshtha/crc-analyst-model-training -p reports/kaggle_runs/03 --force` — Exit code: 0
6. `python scripts/ingest_kaggle_run.py --phase 03` — Exit code: 0 (8/8 files passed SHA-256 verification)
7. `python scripts/package_for_kaggle.py --mode dev-data` — Exit code: 0 (391 test samples purged; 0 test samples in dev-data)
8. `python -m pytest` — Exit code: 0 (31/31 passed locally across all test suites)

---

### Kaggle Runs Referenced:
- **Kernel:** `adhyakulshreshtha/crc-analyst-model-training` (Version 6)
- **Status:** `KernelWorkerStatus.COMPLETE`
- **Container Environment:** Python 3.13.18, Linux-6.18.55+-x86_64, Scikit-learn 1.6.1, NumPy 2.1.3, Pytest 8.4.2
- **Hash-Verified:** YES (Cryptographic SHA-256 verified against `outputs_manifest.json`)
- **Execution Log:** `reports/kaggle_runs/03/crc-analyst-model-training.log` and `reports/kaggle_runs/03/test_splits.log`

---

### Files Created/Changed:
- `src/crc_analyst/splits/grouping.py`: Study-aware participant grouping (`group_id = study_accession + "_" + individual_id`) and D-005 eligible set filter.
- `src/crc_analyst/splits/near_duplicates.py`: Fast cosine similarity scanner for high-dimensional MSP vectors.
- `src/crc_analyst/splits/generator.py`: StratifiedGroupKFold split generator with 80:20 outer test holdout and 5-fold development CV.
- `src/crc_analyst/splits/loader.py`: Safe data loader enforcing strict test isolation and sanitizing feature matrices.
- `src/crc_analyst/splits/test_lock.py`: Software test lock mechanism backing `reports/test_lock.json`.
- `tests/test_splits.py`: 7 unit tests (zero group overlap, zero test leakage, test-lock refusal, deterministic regeneration, class support).
- `configs/evaluation.yaml`: Seed 42, 80:20 split, 5-fold CV, single-class cohort metrics, Brier and operating points.
- `reports/evaluation_protocol.md`: Comprehensive evaluation strategy report analysing cohort units, India confounding, and severe class imbalance.
- `reports/preprocessing_design.md`: Preprocessing design evaluating raw, renormalisation, log10 with justified pseudocount ($1.0 \times 10^{-6}$), and rCLR caveats.
- `reports/split_manifest.csv`: Single source of truth split manifest generated on Kaggle (SHA-256: `32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`).
- `reports/split_diagnostics.csv` & `.md`: Class and cohort breakdown across partitions and CV folds.
- `reports/near_duplicate_profiles.csv`: 10 candidate pairs flagged with cosine similarity $\ge 0.999$; 0 identical participants.
- `reports/test_lock.json`: Initial locked state established.
- `kaggle/packages/crc_analyst_data_dev.zip`: Clean development data package (391 test rows purged; zero test rows present).

---

### Observed Results (Not Estimates):
- **Total Eligible Primary Binary Samples:** 1,953 samples (897 CRC, 1,056 Healthy Controls).
- **Unique Participant Groups:** 1,953 unique groups in eligible set. Zero collisions.
- **Partition Allocation:**
  - Development Partition (80%): 1,562 samples (718 CRC, 844 Healthy).
  - Final Test Partition (20%): 391 samples (179 CRC, 212 Healthy) — **LOCKED**.
- **Inner 5-Fold Development Support:**
  - Fold 0: 144 CRC, 169 Healthy (313 total)
  - Fold 1: 144 CRC, 169 Healthy (313 total)
  - Fold 2: 143 CRC, 169 Healthy (312 total)
  - Fold 3: 143 CRC, 168 Healthy (311 total)
  - Fold 4: 144 CRC, 169 Healthy (313 total)
- **Determinism Proof:** Two consecutive split generations on Kaggle produced identical SHA-256 hashes (`32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`).
- **Near-Duplicate Profiles Scan:** 10 pairs exceeded cosine similarity 0.999. None share participant ID; all flagged for review per A3 rule without merging.
- **Dev-Data Package Physical Separation:** `crc_analyst_data_dev.zip` verified to purge all 391 test samples. 0 test samples present in development bundle.

---

### Tests Passed/Failed:
- **Kaggle In-Container Pytest:** 7/7 PASSED (`test_splits.py`) in 7.74s.
- **Local Host Pytest:** 31/31 PASSED across full repository test suite (`test_data_integrity.py`, `test_environment.py`, `test_packaging.py`, `test_report_consistency.py`, `test_splits.py`).
- **Failed Tests:** 0.

---

### Gate Status:
- Acceptance Criteria 1 (Prerequisite A1 check): PASS (D-005 accepted with AUDIT ACCEPTED).
- Acceptance Criteria 2 (Design questions A2 analysed with real numbers): PASS (documented in `reports/evaluation_protocol.md`).
- Acceptance Criteria 3 (Zero prohibited group overlap): PASS (verified by Kaggle and local tests).
- Acceptance Criteria 4 (Adequate training/validation class support): PASS (>100 samples/class per CV fold).
- Acceptance Criteria 5 (Untouched test lock implemented and tested): PASS (`test_lock.py` and `reports/test_lock.json`).
- Acceptance Criteria 6 (Deterministic manifest generated on Kaggle): PASS (proven by two identical runs).
- Acceptance Criteria 7 (Dev-data package contains no test rows): PASS (391 test samples purged).

---

### Decisions Requiring Review:
- **Decision D-006:** PROPOSED Evaluation Protocol & Cross-Validation Strategy. Requires Claude approval before training any models in Prompt 04-K.

---

### Executed vs. Not Executed:
- **Executed:**
  - Grouping and eligible cohort derivation.
  - Near-duplicate cosine similarity scan on full dataset (10 pairs flagged).
  - Authoring `configs/evaluation.yaml`, `reports/evaluation_protocol.md`, `reports/preprocessing_design.md`.
  - Authoring and executing `tests/test_splits.py`.
  - Building `crc_analyst_code.zip`, generating `run_03_splits.ipynb`, and pushing Version 6 to Kaggle.
  - Remote execution on Kaggle CPU container.
  - Downloading and verifying artifacts via SHA-256 against `outputs_manifest.json`.
  - Generating and verifying `crc_analyst_data_dev.zip`.
- **Not Executed:**
  - Model fitting, parameter estimation, or hyperparameter tuning (strictly barred until Prompt 04-K after Claude review gate).
  - Unlocking the final test partition (strictly barred until Prompt 06 Stage B).

---

### Next Proposed Phase:
- **Claude Review Gate:** Claude reviews `reports/evaluation_protocol.md` and approves Decision D-006.
- **Prompt 04-K (BUILD Mode):** Baseline Model A (L1-regularized Logistic Regression / ElasticNet, microbiome-only) on Kaggle CPU with in-fold fitting.

# Changelog — CHANGELOG.md

All notable changes to the CRC Analyst project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0-rc1] - 2026-11-28

### Added (Prompt 15: Final Submission Package, Pitch Presentation & Complete Documentation)
- Authored publication-grade `README.md` with system architecture diagrams, quickstart instructions, and measured empirical test performance ($N=391$, ROC-AUC 0.6935, AP 0.6330, Brier 0.2193, Abstention band `[0.425, 0.525]`).
- Authored comprehensive `MODEL_CARD.md` adhering to Mitchell et al. format with full measured test metrics, 95% bootstrap confidence intervals, calibration curves, cohort generalizability, ethical considerations, and computational carbon footprint (< 0.05 kg CO₂eq).
- Completed curated `DATA_CARD.md` adhering to Gebru et al. format detailing MetaGenoPolis v16.0 provenance, sample audit tables, inclusion/exclusion criteria, and participant grouping.
- Authored interactive judge demonstration guide `docs/DEMO_WALKTHROUGH.md` with a step-by-step narrative for testing all three pre-loaded demo personas (`demo_crc_sample.csv`, `demo_inconclusive_sample.csv`, `demo_control_sample.csv`).
- Authored hackathon pitch package `reports/pitch_presentation.md` featuring problem statement, four core technical innovations, clinical safety architecture, live demo progression, and multi-year translational roadmap.
- Formally verified all 16 project phases (Prompts 00 through 15) complete.

---

## [0.14.0-dev] - 2026-11-28

### Added (Prompt 14: E2E Integration, Security & Failure Paths)
- Authored extensive failure-path test suite `tests/test_failure_paths.py` (9 tests: corrupted binary, oversized uploads, empty files, missing MSP columns, non-numeric values, CSV formula injection defense, offline-vs-app exact probability agreement, multi-session state isolation, no-prediction invariant on malformed input).
- Authored security and privacy test suite `tests/test_security.py` (4 tests: PII scrub patterns for NHS/SSN/emails/phones, prompt injection and jailbreak deflection, `.gitignore` secret protection, in-memory volatile upload processing).
- Created automated repository security scan script `scripts/security_scan.py` scanning 240 project files for private keys, API credentials, and tracked raw data files (0 secrets detected, clean repository).
- Hardened prompt injection defense in `src/crc_analyst/assistant/router.py` to intercept adversarial override strings prior to keyword matching.
- Authored production deployment architecture guide `docs/DEPLOYMENT.md` covering Docker multi-stage containerization, GCP Cloud Run / AWS ECS hosting, Nginx reverse proxy crawler exclusion (`robots.txt`), and health check endpoints.
- Executed full project test suite and logged 100% passing results (90/90 passed) in `reports/test_log.txt`.

---

## [0.13.0-dev] - 2026-11-28

### Added (Prompt 13: Full Streamlit Web Application with Stitch Design System)
- Implemented modern clinical research design system in `app/utils/styling.py` using CSS tokens and visual layout inspired by `stitch design.html` (navy, ink, teal, muted, rose, amber).
- Added SVG-based geometric colon graphic with segmented anatomical regions and status legend.
- Built interactive multi-page Streamlit application in `app/`: `Home.py` (hero, workflow cards, research scope), `1_Analysis.py` (dual-mode assessment, dropdown with 3 demo profiles, probability gauge, feature attribution waterfall, clinical directives), `2_Report.py` (interactive report viewer, HTML and Markdown export), `3_Assistant.py` (FAQ search, report query router, emergency banner), `4_Education.py` (sourced anatomical, symptom, and screening guides), `5_Model_Evidence.py` (transparent model cards, ROC/PR curves, generalizability matrix).
- Generated 3 pre-loaded demo profiles in `app/demo_profiles/`: `demo_crc_sample.csv` (high CRC-like), `demo_inconclusive_sample.csv` (abstention band), `demo_control_sample.csv` (healthy-like).
- Conducted contrast audit in `scripts/check_contrast.py` verifying all text pairings satisfy WCAG 2.1 AA ($\ge 4.5:1$).
- Authored smoke test suite `tests/test_app_smoke.py` (3 passed).

---

## [0.7.0-dev] - 2026-11-28

### Added (Prompt 07-K through Prompt 12: Explainability & Clinical Backend Track)
- Prompt 07-K: Implemented exact linear explainability in `src/crc_analyst/xai/` with numerical residual $< 10^{-12}$ and landed model evidence in `reports/model_evidence/`.
- Prompt 08: Implemented strict CSV validator and inference service in `src/crc_analyst/inference/` with `docs/INPUT_CONTRACT.md`.
- Prompt 09: Implemented sourced symptom guidance engine in `src/crc_analyst/symptoms/` (USPSTF, NCI, CDC, NHS, WHO) with absolute import isolation from ML models.
- Prompt 10: Implemented assessment orchestrator and clinical state machine in `src/crc_analyst/agent/` with session audit logging and dual-signal triage.
- Prompt 11: Implemented clinical report and contextual question generator in `src/crc_analyst/report/` with Markdown and print-ready HTML outputs.
- Prompt 12: Implemented hybrid assistant router in `src/crc_analyst/assistant/` with PII sanitization and offline TF-IDF FAQ lookup.

---

## [0.6.0-dev] - 2026-11-28

### Added (Prompt 06-K: Calibration, Lock & Locked Final Test Evaluation — BUILD & INGEST)
- Implemented calibration module `src/crc_analyst/models/calibration.py`: Platt sigmoid scaling, isotonic regression comparison, Youden's J threshold optimization, and abstention policy.
- Evaluated calibration methods on Kaggle development folds: Sigmoid Platt calibration selected (Brier: 0.2106, ECE: 0.0918 vs uncalibrated Brier: 0.2591, ECE: 0.1725).
- Locked optimal decision threshold at `0.475` (Youden J: 0.4068, Sensitivity: 0.6080, Specificity: 0.7988) and abstention band `[0.425, 0.525]`.
- Serialized frozen development model to `models/dev/final_model_pipeline.joblib` and locked in `configs/final_model_lock.yaml`.
- Created local git checkpoint tag `pre-final-test-lock`.
- Received explicit human authorization `"PROCEED TO FINAL TEST"`.
- Built test-only package and runner notebook `kaggle/run_06b_final_eval.ipynb`.
- Executed locked final evaluation on Kaggle CPU container (Kernel Version 13, COMPLETE).
- Unlocked test partition exactly once (audited in `reports/test_lock.json`).
- Ingested and cryptographically verified 13/13 artifacts in `reports/kaggle_runs/06B/outputs_manifest.json`.
- Measured real test set performance on 391 held-out samples: ROC-AUC = **0.6935** (95% CI: [0.6353, 0.7446]), AP = **0.6330** (95% CI: [0.5742, 0.7063]), Brier = **0.2193** (95% CI: [0.2076, 0.2322]), Sensitivity = **0.5647**, Specificity = **0.7738**.
- Abstention analysis on test partition: 25.06% inconclusive rate; answered accuracy = **70.65%**, answered specificity = **81.21%**, answered sensitivity = **57.03%**.
- Landed production model `models/final/final_model_pipeline.joblib`, `models/final/feature_schema.json`, `models/final/artifact_manifest.json`, `reports/final_metrics.json`, and publication figures in `reports/figures/`.
- Created master prompt `prompt2.md` for parallel execution of Prompts 08–13.
- Full local test suite passing: 42/42 tests clean.

---

## [0.5.0-dev] - 2026-11-28

### Added (Prompt 05-K: Model B and Controlled Comparison on Kaggle — BUILD & INGEST)
- Implemented Model B Pipeline `src/crc_analyst/models/model_b.py`: ColumnTransformer combining 2,543 MSP features with audited demographics (`age`, `gender_num`, `bmi`), Demographics-Only baseline, and Random Forest comparator.
- Implemented data loading extension `load_development_dataset_with_demographics` in `src/crc_analyst/models/data.py`.
- Implemented training and comparison engine `src/crc_analyst/models/train_model_b.py`.
- Authored unit test suite `tests/test_model_b.py` (3/3 passed).
- Built Kaggle runner notebook `kaggle/run_05_model_b.ipynb` and executed on Kaggle CPU container (Kernel Version 9).
- Remote Kaggle execution completed cleanly: 3/3 in-container unit tests passed in 1.58s (`reports/dev/test_model_b.log`).
- Verified 100% bit-for-bit determinism across two consecutive runs on Kaggle (`reports/dev/model_b_determinism_proof.json`).
- Ingested and cryptographically verified 6/6 artifacts in `reports/kaggle_runs/05/outputs_manifest.json`.
- Completed matched complete-case analysis (N = 1,377): Model A (0.7368) vs Model B (0.7406) vs Demographics-Only (0.6217).
- Completed full development set evaluation (N = 1,562): Model A (0.7222) vs Model B (0.7356) vs Demographics-Only (0.6128) vs Random Forest (0.8438).
- Authored formal model selection report `reports/model_selection.md` and formulated Decision `D-018` (recommending Model A as primary deployment model).
- Full local test suite passing: 38/38 tests clean.

---

## [0.4.0-dev] - 2026-11-28

### Added (Prompt 04-K: Baseline Model A on Kaggle CPU — BUILD, RUN & INGEST)
- Implemented Model A Pipeline `src/crc_analyst/models/model_a.py`: PrevalenceFilter (5% min prevalence threshold), Log10Pseudocount ($1.0 \times 10^{-6}$), StandardScaler, and LogisticRegression (L1 penalty, solver="saga", C=0.5, class_weight="balanced").
- Implemented development data loader `src/crc_analyst/models/data.py`: enforces zero test partition row exposure and sanitizes feature matrices to MSP abundance signals only.
- Implemented training engine `src/crc_analyst/models/train_model_a.py`: 5-fold cross-validation, dummy baselines (most frequent, stratified), and label permutation sanity test.
- Authored unit test suite `tests/test_model_a.py` (4/4 passed).
- Built Kaggle runner notebook `kaggle/run_04_model_a.ipynb` and executed on Kaggle CPU container (Kernel Version 8).
- Remote Kaggle execution completed cleanly: 4/4 in-container unit tests passed in 1.41s (`reports/dev/test_model_a.log`).
- Verified 100% bit-for-bit determinism across two consecutive runs on Kaggle (`reports/dev/model_a_determinism_proof.json`).
- Ingested and cryptographically verified 6/6 artifacts in `reports/kaggle_runs/04/outputs_manifest.json`.
- Established Model A Baseline performance: Pooled ROC-AUC = 0.7222, Average Precision = 0.7113, Brier = 0.2591, Sensitivity = 0.6314, Specificity = 0.6934, Sens@90Spec = 0.3783.
- Verified label permutation test collapsed to ROC-AUC = 0.4756 (random chance), confirming no feature leakage and genuine biological signal.
- Serialized Model A fitted on all 1,562 development samples to `models/dev/model_a_dev.joblib` (52,784 B, SHA-256 verified).
- Pinned runtime inference candidate dependencies from Kaggle container in `requirements-inference.txt`.
- Confirmed test lock in `reports/test_lock.json` remains strictly locked (0 unlocks).
- Full local test suite passing: 35/35 tests clean.

---

## [0.3.2-dev] - 2026-11-28

### Added (Prompt 03-K: Participant/Cohort-Aware Splits on Kaggle — BUILD & INGEST)
- Implemented study-aware participant grouping `src/crc_analyst/splits/grouping.py` combining `study_accession` and `individual_id` into `group_id`. Verified 1,953 unique groups in primary eligible binary cohort (CRC=897, Healthy=1,056) with zero cross-cohort collisions.
- Implemented high-dimensional MSP profile near-duplicate scanner `src/crc_analyst/splits/near_duplicates.py`. Detected 10 candidate pairs with cosine similarity $\ge 0.999$; verified zero participant collisions and flagged for review without merging (`reports/near_duplicate_profiles.csv`).
- Implemented split generator `src/crc_analyst/splits/generator.py` allocating an 80% Development partition (1,562 samples) and a locked 20% Test partition (391 samples), with 5 group-stratified cross-validation folds on Development.
- Implemented software test lock `src/crc_analyst/splits/test_lock.py` and safe training data loader `src/crc_analyst/splits/loader.py`, preventing test row exposure and sanitizing feature matrices.
- Authored formal evaluation architecture `reports/evaluation_protocol.md` (Decision `D-006` PROPOSED) addressing cohort units, single-class India cohorts (Dhakan healthy specificity-only, Gupta CRC sensitivity-only), and severe class imbalance.
- Authored transformation design `reports/preprocessing_design.md` analyzing raw, renormalisation, log10 pseudocount ($1.0 \times 10^{-6}$), and rCLR caveats.
- Executed authoritative split generation on Kaggle CPU container (Kernel Version 6). Verified 100% determinism via two consecutive runs producing identical SHA-256 (`32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`).
- Executed unit tests on Kaggle: `test_splits.py` passed 7/7 tests in 7.74s (`reports/kaggle_runs/03/test_splits.log`).
- Ingested and cryptographically verified 8/8 artifacts in `reports/kaggle_runs/03/outputs_manifest.json`.
- Generated development bundle `crc_analyst_data_dev.zip` via `package_for_kaggle.py --mode dev-data` with all 391 test samples purged.
- Verified 31/31 unit tests passing locally across full project test suite.

---

## [0.3.1-dev] - 2026-11-28

### Added (Prompt K00: Kaggle Execution Protocol & Packaging Tools — MODE: BUILD)
- Implemented multi-mode packaging tool `scripts/package_for_kaggle.py` supporting `code`, `full-processed`, `dev-data`, `test-only`, and `artifacts` modes with SHA-256 manifests.
- Implemented packaging test suite `tests/test_packaging.py` (6/6 passed): verified exclusion of `.env`, secrets, `.git`, `__pycache__`, and verified anti-leakage invariant that `dev-data` contains zero test partition rows.
- Implemented Kaggle runtime runner `src/crc_analyst/kaggle_runtime.py` and `notebooks/kaggle/_runner_template.py`: automated telemetry capture (`kaggle_env.json`), input SHA-256 manifest validation, `sys.path` injection, and output packaging with `outputs_manifest.json`.
- Implemented smoke test CLI `python -m crc_analyst.kaggle_runtime smoke` to verify environment, imports, and StratifiedGroupKFold in Kaggle runtime.
- Implemented ingest automation tool `scripts/ingest_kaggle_run.py` to verify output hashes and record runtime library versions.
- Authored comprehensive Kaggle manual `docs/KAGGLE_RUNBOOK.md` covering UI procedures, checklists, and safety boundaries.
- Built initial packages `crc_analyst_code.zip` (47,824 B, SHA-256: `96eeeba5...`) and `crc_analyst_data_full.zip` (6,652,154 B, SHA-256: `d102a52e...`).
- Formulated `D-016` (PROPOSED: CPU default) and `D-017` (PROPOSED: Pinned inference requirements & portable export) in `DECISIONS.md`.
- Updated `ARCHITECTURE.md`, `AGENTS.md`, `TESTING.md`, `TASKS.md`, and `MEMORY.md`.

## [0.3.0-dev] - 2026-11-28

### Added (Prompt 03A: Kaggle Cloud Training Integration)
- Verified official Kaggle CLI 2.2.5 installation and integrated safe authentication checker `scripts/check_kaggle_auth.py` that masks credentials.
- Documented cloud compute quotas: free 4-core CPU, 30 GB RAM with unlimited runtime (ideal for Scikit-learn Model A and Model B) and 30 hrs/week Nvidia GPU quota (reserved for optional XGBoost comparator).
- Established Kaggle training workspace:
  - `kaggle/kernel-metadata.json`: Specification for `crc-analyst-model-training`.
  - `kaggle/dataset-metadata.json`: Private visibility dataset definition with CC-BY-4.0 license.
  - `kaggle/requirements.txt`: Pinned cloud runtime dependencies.
  - `kaggle/README.md`: End-to-end operation manual.
- Implemented standalone reproducible cloud training kernel `kaggle/training_pipeline.ipynb`:
  - Zero-test enforcer: asserts 0 test-set samples exist in uploaded bundle.
  - 5-fold StratifiedGroupKFold on development folds preserving participant/cohort boundaries.
  - Model A LogisticRegression baseline with L2 regularisation.
  - Dual artifact export: Scikit-learn `.joblib` pipelines AND pure-JSON model weights/feature schemas (`model_a_weights.json`, `feature_schema.json`).
  - Cryptographic SHA-256 `training_manifest.json` generation.
- Built dataset staging script `scripts/kaggle_prepare_dataset.py`: stages sample metadata, analysis matrix Parquet, and feature annotations while strictly excluding locked test partition samples (`split == 'test'`).
- Built automated push script `scripts/kaggle_push.py` with explicit `--confirm` user authorization safeguard.
- Built monitoring and retrieval script `scripts/kaggle_monitor.py` supporting status polling, live log streaming, and output bundle download.
- Built cryptographic verification tool `scripts/verify_artifacts.py` validating SHA-256 hashes against `training_manifest.json`.
- Formulated and accepted Architectural Decision Record `D-015` in `DECISIONS.md`.
- Authored comprehensive training guide `docs/KAGGLE_TRAINING_GUIDE.md` for Prompts 04–06.

## [0.2.1-dev] - 2026-11-28

### Added (Prompt 02-R1: Targeted Corrections to Data Audit)
- Formally accepted Decision Record `D-005` in `DECISIONS.md` with three mandatory clinical caveats: (a) dataset-QC-passed limitation, (b) intended use restricted to adults >= 18 yrs, (c) post-surgery `t2` samples excluded.
- Reconciled narrative report and machine summary JSON: eliminated hand-typed estimates and generated `reports/data_audit_report.md` programmatically from summary metrics.
- Recomputed exact sample sum percentiles: verified that `reports/data_audit_summary.json` holds exact values (all samples median 0.000224836; eligible set median 0.000224286); smallest non-zero feature value is 0.000000000318; zero-sum sample is `SRS2267553` (flagged `to_exclude = yes`, not in eligible set).
- Corrected demographic missingness narrative: identified `PRJNA763023` (100% Age, Gender, BMI) and `PRJNA608088` (100% Age, BMI) as 100% missing cohorts, and noted whole-cohort missingness shortcut risk.
- Clarified longitudinal participant pairs: confirmed all 28 longitudinal pairs in `PRJDB4176` are 100% CRC patients.
- Reconciled cohort definitions and distributions at dual granularities: 15 study accessions vs 17 subcohort keys (`reports/cohort_class_distribution.csv` updated with `study_name`, `country`, `subcohort_key`).
- Classified abundance semantics into verified vs unverified sub-claims with direct quotes from workbook legend and DOI repository text; removed unverified claims of "mathematical validity" or "non-compositionality".
- Relabeled 104 vs 105 contamination discrepancy as `DOCUMENTED_NONMATERIAL`, quoting legend sheet Cell `C9` verbatim and noting non-materiality for `D-005`.
- Generated detailed exclusion reason cross-tabulation: `reports/exclusion_reason_by_cohort.csv` documenting reasons per cohort and accounting for all 8 multi-reason samples.
- Regenerated `reports/participant_duplicates.csv` with one row per sample and verified that composite key `study_accession + "_" + individual_id` is 100% unique across all 2,340 samples except for the 28 longitudinal pairs.
- Added automated consistency test suite `tests/test_report_consistency.py` (5/5 passed; total 13/13 tests passing across suite).
- Formulated proposed policy `D-014` in `DECISIONS.md` and created cryptographic manifest `data/processed_manifest/checksums.json`; updated `.gitignore` to ignore processed matrices.
- Executed environment check for `D-013` and documented failing import `_stats_pythran` due to Windows Smart App Control with safe alternatives (WSL2, Docker).

---

## [0.2.0-dev] - 2026-11-28

### Added (Prompt 02: Scientific Data Audit & Verified Analysis Matrix)
- Implemented reusable data audit engine `src/crc_analyst/data_audit.py` to audit metadata, abundance signals, and annotations.
- Generated processed analysis matrix in Parquet format: `data/processed/analysis_matrix.parquet` (2,340 samples × 2,543 MSPs, 0 NaN/Inf/negatives, 89.80% zeros).
- Generated aligned metadata tables: `data/processed/sample_metadata.csv` (with `target_binary`, `is_adenoma`, `eligible_primary_proposed`), `data/processed/adenoma_metadata.csv` (211 isolated adenomas), and `data/processed/feature_annotations.csv` (2,543 GTDB r220 annotations).
- Verified exact 100% joins between sample IDs (2,340 samples) and MSP IDs (2,543 features) across all files (0 diff).
- Cross-tabulated exclusion flags: confirmed 105 `excluded` contamination samples are a strict subset of 202 `to_exclude` samples; resolved the 104 vs 105 legend documentation discrepancy.
- Verified primary binary analysis cohort count: exactly 1,953 samples (897 CRC, 1,056 Healthy) under `to_exclude` filter.
- Discovered and differentiated participant duplicate types: 28 true longitudinal timepoint pairs (`t1`/`t2` in PRJDB4176, where `t2` is excluded) vs 18 cross-study local ID collisions requiring a composite participant key (`study_accession + "_" + individual_id`).
- Identified and alerted on critical single-class cohort confounding in India (`PRJNA397112` 74 healthy vs `PRJNA531273` 11 CRC).
- Quantified demographic missingness across cohorts: Age 218 (9.3%), Gender 240 (10.3%), BMI 270 (11.5%).
- Verified abundance measurement semantics: Meteor mean normalized gene coverage signal across 100 core marker genes per MSP (non-negative continuous floats, median sample sum ~0.00020).
- Published four diagnostic figures in `reports/figures/`: `cohort_class_distribution.png`, `sample_sums_distribution.png`, `feature_prevalence_distribution.png`, `demographic_missingness.png`.
- Authored comprehensive audit reports: `reports/data_audit_report.md` and machine-readable `reports/data_audit_summary.json`.
- Implemented executed Jupyter exploration notebook: `notebooks/01_data_audit.ipynb`.
- Implemented and passed automated test suite: `tests/test_data_integrity.py` (8/8 passed).

---

## [0.1.0-dev] - 2026-11-28

### Added (Prompt 01: Workspace, Environment, Architecture & Reproducibility)
- Configured Python 3.13.12 virtual environment at `.venv` with editable package installation (`pip install -e .` -> `crc-analyst==0.1.0.dev0`).
- Generated pinned dependencies manifests: `requirements.txt` (runtime) and `requirements-dev.txt` (test/lint).
- Established full package directory skeleton under `src/crc_analyst/` with 10 subpackages: `data`, `splits`, `models`, `xai`, `inference`, `agent`, `symptoms`, `content`, `report`, `assistant`.
- Created centralized paths configuration: `configs/paths.yaml` and config loader `src/crc_analyst/config.py` with `GLOBAL_SEED=42`.
- Located and protected all 3 raw source dataset files in `data/raw/` with filesystem read-only permissions.
- Generated cryptographic SHA-256 raw file manifest: `data/raw_manifest/checksums.json`.
- Implemented environment verification CLI `scripts/check_env.py` and unit tests `tests/test_environment.py`.
- Formatted and linted code: `ruff check src/ tests/ scripts/` passed with 0 errors.
- Documented hardware and OS environment in `reports/environment_report.md`.
- Documented ADR `D-013`: Recorded environmental blocker regarding Windows 11 Smart App Control (SAC) policy blocking unsigned PyPI binary C-extension DLLs.

### Added (Prompt 00: Governance and Specification Setup)
- Created the foundational documentation-first governance and specification suite at the repository root:
  - `PRD.md`, `AGENTS.md`, `DESIGN.md`, `ARCHITECTURE.md`, `RULES.md`, `MEMORY.md`, `DECISIONS.md`, `TASKS.md`, `DATA_CARD.md`, `MODEL_CARD.md`, `TESTING.md`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `.env.example`, `.gitignore`, `robots.txt`.
- Initialized local Git repository (`git init`) and checkpoint commit `323acab`.
- Verified native Antigravity workspace rule mechanism: `AGENTS.md` is discovered natively as an always-on directory rule.

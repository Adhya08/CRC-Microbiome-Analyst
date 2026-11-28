# Master Tasks and Traceability Matrix — TASKS.md

**Document ID:** TSK-001  
**Project:** CRC Analyst  
**Status:** ACTIVE LIVING CHECKLIST  
**Last Updated:** 2026-11-28  

---

## 1. Phase Dependency Roadmap (Prompts 00–15)

```mermaid
flowchart TD
    P00["Prompt 00: Governance & Specs"] --> P01["Prompt 01: Reproducibility & Env"]
    P01 --> P02["Prompt 02: Scientific Data Audit"]
    P02 --> K00["Prompt K00: Kaggle Packaging & Runner Protocol"]
    K00 --> P03K["Prompt 03-K: Splits & Protocol on Kaggle"]
    P03K -->|CLAUDE REVIEW GATE| P04K["Prompt 04-K: Baseline Model A on Kaggle (CPU)"]
    P04K --> P05K["Prompt 05-K: Model B & Comparators on Kaggle"]
    P05K -->|CLAUDE REVIEW GATE| P06K["Prompt 06-K: Calibration & Locked Final Evaluation"]
    P06K --> P07K["Prompt 07-K: Explainable AI & Evidence on Kaggle"]
    P06K --> P08["Prompt 08: Inference Engine & Portable Export"]
    P01 -.-> P09["Prompt 09: Symptom Rules & Education"]
    P08 --> P10["Prompt 10: Deterministic Agent"]
    P09 --> P10
    P07K --> P11["Prompt 11: Final Report & Questions"]
    P10 --> P11
    P09 --> P12["Hybrid Assistant Router"]
    P11 --> P12
    P08 & P10 & P11 & P12 --> P13["Prompt 13: Streamlit UI"]
    P13 -->|CLAUDE REVIEW GATE| P14["Prompt 14: E2E Integration & Security"]
    P14 --> P15["Prompt 15: Demo & Pitch Package"]
```

---

## 2. Phase-by-Phase Execution Checklist

### [DONE-VERIFIED] Prompt 00 — Governance & Specification Files (Documentation-First)
- [x] Inspect workspace and discover source handoff documents (`docs/source/`).
- [x] Verify native Antigravity workspace rule mechanism (`agy-customizations`).
- [x] Initialize Git repository (`git init`).
- [x] Author core governance files (PRD, AGENTS, DESIGN, ARCHITECTURE, RULES, MEMORY, DECISIONS, TASKS, DATA_CARD, MODEL_CARD, TESTING, SECURITY, README, CHANGELOG, .env.example, .gitignore, robots.txt).
- [x] Run automated validation checks (26/26 passed in `scripts/verify_p00.py`).
- [x] Create local Git checkpoint commit (`[master 323acab]`).
- [x] Generate formal handoff report (`reports/handoffs/00_handoff.md`).

---

### [DONE-VERIFIED / BLOCKED ON C-EXTENSIONS] Prompt 01 — Workspace, Environment, Architecture & Reproducibility
- [x] Prerequisite: Prompt 00 accepted.
- [x] Inspect hardware and environment: OS, CPU, RAM, disk, Python runtimes (`reports/environment_report.md`).
- [x] Copy raw dataset files into `data/raw/` and set read-only attributes.
- [x] Compute SHA-256 raw checksums and generate `data/raw_manifest/checksums.json`.
- [x] Create directory skeleton (`src/crc_analyst/` with 10 subpackages, `configs/`, `reports/`, etc.).
- [x] Create `configs/paths.yaml` and `src/crc_analyst/config.py` with `GLOBAL_SEED=42`.
- [x] Create virtual environment with Python 3.13.12 and install packages in editable mode (`pip install -e .`).
- [x] Pin exact versions in `requirements.txt` and `requirements-dev.txt`.
- [x] Implement `scripts/check_env.py` and `tests/test_environment.py`.
- [x] Run linting: `ruff check src/ tests/ scripts/` (0 errors).
- [x] Run tests: `pytest -v tests/test_environment.py` (4/4 pure-Python tests pass).
- [!] **ENVIRONMENTAL BLOCKER IDENTIFIED (D-013):** Windows Defender Smart App Control blocks unsigned PyPI binary C-extensions (`.pyd`). Requires user to switch SAC to Evaluation/Off in Windows Security before running C-extensions.

---

### [DONE-VERIFIED / D-005 ACCEPTED] Prompt 02 & Prompt 02-R1 — Raw Dataset Audit, Targeted Corrections & Matrix
- [x] Prerequisite: Prompt 01 passed; raw files present with matching SHA-256 checksums.
- [x] **D-005 Formally ACCEPTED:** Policy excludes `to_exclude == yes`; adenomas preserved separately; 3 mandatory caveats recorded.
- [x] Inspect metadata workbook sheets, legend, header types, and column mappings (3 sheets, 34 columns).
- [x] Audit abundance TSV: 2,340 sample columns, 2,543 MSP rows, 89.80% zeros, sample sums recomputed and verified.
- [x] Verify exact join: 100% match between metadata sample IDs and abundance TSV columns (0 diff).
- [x] Verify exact join: 100% match between abundance MSP IDs and GTDB r220 annotations (0 diff).
- [x] Investigate abundance measurement semantics: classified into verified vs unverified sub-claims with exact quotes.
- [x] Cross-tabulate `excluded` vs. `to_exclude`: 105 contamination samples strictly subsumed in 202 `to_exclude` samples.
- [x] Relabel 104 vs 105 discrepancy as `DOCUMENTED_NONMATERIAL`: legend sheet Cell C9 states 104; column contains 105.
- [x] Audit demographic missingness: Age 218 (9.3%), Gender 240 (10.3%), BMI 270 (11.5%) (`reports/demographic_missingness.csv`).
- [x] Corrected demographic narrative: PRJNA763023 (100% Age/Gender/BMI) and PRJNA608088 (100% Age/BMI) are 100% missing cohorts.
- [x] Identify repeated participants: 28 true longitudinal timepoint pairs (all CRC in PRJDB4176), 18 cross-study local ID collisions (`reports/participant_duplicates.csv` regenerated with 1 row per sample).
- [x] Analyze cohorts at dual granularities: 15 study accessions vs 17 subcohort keys (`reports/cohort_class_distribution.csv`).
- [x] Document exclusion reasons by cohort and overlaps: `reports/exclusion_reason_by_cohort.csv` produced.
- [x] Build aligned analysis matrix: `data/processed/analysis_matrix.parquet` (2,340 samples × 2,543 MSPs).
- [x] Save `data/processed/sample_metadata.csv` (with `target_binary`, `is_adenoma`, `eligible_primary_proposed`).
- [x] Save `data/processed/feature_annotations.csv` and `data/processed/adenoma_metadata.csv`.
- [x] Create cryptographic manifest for processed datasets: `data/processed_manifest/checksums.json` under proposed policy `D-014`.
- [x] Deliver `reports/data_audit_report.md` (programmatically generated) and `reports/data_audit_summary.json`.
- [x] Generate publication-quality audit figures in `reports/figures/`.
- [x] Implement executed Jupyter notebook `notebooks/01_data_audit.ipynb`.
- [x] Pass automated test suites: `pytest -v tests/test_data_integrity.py tests/test_report_consistency.py` (13/13 passed).

---

### [NOT STARTED] Prompt 03 — Participant/Cohort-Aware Splits & Preprocessing Design
- [ ] Prerequisite: Prompt 02 accepted (`D-005` accepted).
- [ ] **CLAUDE REVIEW GATE:** Splits protocol must be approved before Prompt 04.

---

### [DONE-VERIFIED] Prompt 03A — Initial Kaggle Cloud Training Integration
- [x] Verified Kaggle CLI installation (`kaggle.exe` 2.2.5) and authentication (`adhyakulshreshtha`).
- [x] Assessed compute resources and quotas (4-core CPU, 30 GB RAM, unlimited runtime vs Nvidia GPU 30 hrs/wk).
- [x] Created private dataset metadata (`kaggle/dataset-metadata.json`) with CC-BY-4.0 license.
- [x] Created kernel metadata (`kaggle/kernel-metadata.json`) pointing to `adhyakulshreshtha/crc-analyst-model-training`.
- [x] Pinned runtime dependencies in `kaggle/requirements.txt`.
- [x] Implemented dataset staging script (`scripts/kaggle_prepare_dataset.py`) strictly excluding locked test partition.
- [x] Implemented push CLI tool (`scripts/kaggle_push.py`) and monitoring CLI (`scripts/kaggle_monitor.py`).
- [x] Verified initial cloud execution and end-to-end artifact download / cryptographic verification.

---

### [DONE-VERIFIED] Prompt K00 — Kaggle Execution Protocol, Packaging & Runner (BUILD / INGEST)
- [x] Prerequisite: Prompt 02-R1 completed, initial Kaggle auth active.
- [x] Added D-015 (ACCEPTED), D-016 (PROPOSED), D-017 (PROPOSED) in `DECISIONS.md`.
- [x] Implemented `scripts/package_for_kaggle.py` supporting package modes: `code`, `full-processed`, `dev-data`, `test-only`, and `artifacts` with SHA-256 manifests.
- [x] Implemented `tests/test_packaging.py` validating zero-test rows in `dev-data` and refusal of `test-only` without confirmation flag (6/6 passed).
- [x] Implemented runtime runner `src/crc_analyst/kaggle_runtime.py` and `notebooks/kaggle/_runner_template.py` with `kaggle_env.json` logging.
- [x] Implemented smoke test CLI `python -m crc_analyst.kaggle_runtime smoke` and standalone notebook `kaggle/k00_smoke_test.ipynb`.
- [x] Authored human step manual `docs/KAGGLE_RUNBOOK.md`.
- [x] Executed smoke test on Kaggle (RUN mode): kernel version 4 completed cleanly (`KernelWorkerStatus.COMPLETE`).
- [x] Executed K00 INGEST mode via `scripts/ingest_kaggle_run.py`: verified SHA-256 hashes against `outputs_manifest.json`, recorded `kaggle_env.json` (Python 3.13.18, Scikit-learn 1.6.1, NumPy 2.1.3), and pinned `requirements-inference.txt`.

---

### [DONE-VERIFIED] Prompt 03-K — Participant/Cohort-Aware Splits on Kaggle (BUILD / INGEST)
- [x] Prerequisite: K00 INGEST complete; AUDIT ACCEPTED by user on 2026-11-28 (`D-005`).
- [x] Evaluate cohort granularity options and single-class India cohorts in `reports/evaluation_protocol.md`.
- [x] Near-duplicate profile scan (10 candidate pairs flagged at threshold $\ge 0.999$, zero identical participant collisions).
- [x] Generate authoritative split manifest on Kaggle (Version 6, SHA-256: `32b4e53ac49802a75179a27e44988925725d3fd8c488230f01dbbdab28669469`).
- [x] Determinism verified on Kaggle via two consecutive identical runs (`determinism_proof.json`).
- [x] Pytest suite executed in Kaggle Linux container: 7/7 PASSED in 7.74s (`reports/kaggle_runs/03/test_splits.log`).
- [x] Cryptographic verification and ingestion of 8/8 artifacts (`reports/kaggle_runs/03/outputs_manifest.json`).
- [x] Build and verify `dev-data` package (`crc_analyst_data_dev.zip`) contains zero test samples (391 test samples purged).
- [x] Software test lock initialized and verified (`reports/test_lock.json`).
- [ ] **CLAUDE REVIEW GATE:** Splits protocol and evaluation strategy submitted as PROPOSED (`D-006`); awaiting Claude approval before Prompt 04-K.

---

### [DONE-VERIFIED] Prompt 04-K — Baseline Model A on Kaggle (CPU) (BUILD / INGEST)
- [x] Prerequisite: `reports/split_manifest.csv` committed; `dev-data` verified test-free.
- [x] CPU only execution (`D-016`), fixed `n_jobs`, threadpool info recorded in `kaggle_env.json`.
- [x] Two identical runs on Kaggle proving deterministic predictions (`reports/dev/model_a_determinism_proof.json`).
- [x] Label permutation sanity test (ROC-AUC collapsed to 0.4756) and dummy baselines (0.5000 / 0.4950).
- [x] INGEST: verified outputs manifest and hashes; confirmed test lock remains strictly intact (`reports/test_lock.json`).
- [x] Overall Pooled 5-Fold CV Metrics: ROC-AUC = 0.7222, Average Precision = 0.7113, Brier = 0.2591, Sens@90Spec = 0.3783.
- [x] In-Container Pytest: `test_model_a.py` passed 4/4 tests cleanly.

---

### [DONE-VERIFIED] Prompt 05-K — Model B and Optional Comparator on Kaggle (BUILD / INGEST)
- [x] Prerequisite: Prompt 04-K passed review.
- [x] Complete-case demographic eligibility analysis (PRJNA763023 whole-cohort missingness audited).
- [x] Matched complete-case comparison (N = 1,377): Model A (0.7368) vs Model B (0.7406) vs Demographics-Only (0.6217).
- [x] Full development set comparison (N = 1,562): Model A (0.7222) vs Model B (0.7356) vs Demographics-Only (0.6128) vs Random Forest (0.8438).
- [x] Remote Kaggle execution (Kernel Version 9, COMPLETE) with bit-for-bit determinism verified.
- [x] In-container Pytest: `test_model_b.py` passed 3/3 tests in 1.58s.
- [x] Authored formal model selection report `reports/model_selection.md` formulating Decision `D-018`.
- [x] **CLAUDE REVIEW GATE:** Model selection decision (`D-018`) submitted before Prompt 06-K.

---

### [COMPLETED] Prompt 06-K — Calibration, Lock & Locked Final Evaluation (BUILD-A/INGEST-A, BUILD-B/INGEST-B)
- [x] **Stage A (Freeze):** Fit calibration on validation folds, lock configuration in `configs/final_model_lock.yaml`. Stop and tag `pre-final-test-lock`.
- [x] **Review Gate:** Explicit human command `"PROCEED TO FINAL TEST"` received and verified.
- [x] **Stage B (Final Test Unlock):** Build `test-only` package with `--i-confirm-final-test`. Single unlock logged on Kaggle; evaluate final metrics. No refit.
  - Final Test Results ($N=391$): ROC-AUC = **0.6935** (95% CI: [0.6353, 0.7446]), AP = **0.6330** (95% CI: [0.5742, 0.7063]), Brier = **0.2193** (95% CI: [0.2076, 0.2322]), ECE = **0.1584**, Sensitivity = **0.5647**, Specificity = **0.7738**.
  - Abstention Band: `[0.425, 0.525]`, Inconclusive Rate = **25.06%**, Answered Accuracy = **70.65%**, Answered Specificity = **81.21%**.
  - Cryptographically verified artifacts landed in `models/final/` and `reports/`.

---

### [IN PROGRESS] Prompt 07-K — Explainable AI & Evidence Artifacts on Kaggle (BUILD / INGEST)
- [ ] Compute logit reconstruction, GTDB mapping, and fidelity verifications on Kaggle using held-out example rows.
- [ ] Feature contributions and schema validation artifacts.

---

### [NOT STARTED] Prompt 08 — Inference Service, Schema Validation & Portable Export (D-017)
- [ ] Prerequisite: Prompt 06 complete.

---

### [COMPLETED] Prompt 09 — Medical Educational Content & Symptom Guidance Module
- [x] Sourced medical evidence `content/sources.yaml` (USPSTF 2021, NCI, CDC, NHS, WHO).
- [x] Deterministic symptom rules `content/symptom_rules.yaml`.
- [x] Educational markdown guides `content/education/*.md`.
- [x] Symptom rule engine `src/crc_analyst/symptoms/engine.py` (zero imports of ML models).
- [x] Verified via `tests/test_symptoms.py` (6/6 passed).

---

### [COMPLETED] Prompt 10 — Deterministic Assessment Agent & State Machine
- [x] Clinical state machine `src/crc_analyst/agent/states.py`.
- [x] Orchestrator with transition validation & session memory `src/crc_analyst/agent/orchestrator.py`.
- [x] Dual-signal synthesis (microbiome probability + symptom triage category).
- [x] Verified via `tests/test_agent.py` (6/6 passed).

---

### [COMPLETED] Prompt 11 — Final Report Generation & Contextual Suggested Questions
- [x] Question templates `content/question_templates.yaml`.
- [x] Contextual question selector `src/crc_analyst/report/questions.py` (max 5 questions).
- [x] Clinical report generator `src/crc_analyst/report/generator.py` (Markdown & print-styled HTML).
- [x] Verified via `tests/test_report.py` (3/3 passed).

---

### [COMPLETED] Prompt 12 — Offline FAQ & Optional LLM API Routing
- [x] FAQ knowledge base `content/faq.yaml`.
- [x] Report QA handler `src/crc_analyst/assistant/report_qa.py`.
- [x] Hybrid router `src/crc_analyst/assistant/router.py` (PII sanitization, emergency detection, jailbreak defense).
- [x] Verified via `tests/test_assistant.py` (5/5 passed).

---

### [COMPLETED] Prompt 13 — Full Streamlit UI Design & Implementation
- [x] Design token alignment with Stitch design (`app/utils/styling.py`, geometric colon illustration, WCAG AA compliance).
- [x] 6-page interactive app (`Home.py`, `1_Analysis.py`, `2_Report.py`, `3_Assistant.py`, `4_Education.py`, `5_Model_Evidence.py`).
- [x] Pre-loaded demo profiles (`demo_crc_sample.csv`, `demo_inconclusive_sample.csv`, `demo_control_sample.csv`).
- [x] Contrast ratio verification (`scripts/check_contrast.py`, all ratios $\ge 4.5:1$).
- [x] Verified via `tests/test_app_smoke.py` (3/3 passed) and live web server on `http://localhost:8501`.

---

### [COMPLETED] Prompt 14 — E2E Integration, Security, Failure Paths & Deployment
- [x] Failure-path test suite `tests/test_failure_paths.py` (9 tests passed).
- [x] Security test suite `tests/test_security.py` (4 tests passed).
- [x] Security scan script `scripts/security_scan.py` (0 secrets detected, clean repository).
- [x] Deployment architecture specification `docs/DEPLOYMENT.md` (Docker, Cloud Run, Nginx, robots.txt crawler exclusion).
- [x] Full test execution logged to `reports/test_log.txt` (90/90 passed, 100%).
- [x] Robots.txt deployment verification noted as PENDING live infrastructure deployment.

---

### [COMPLETED] Prompt 15 — Demo, README, Model Card, Limitations & Pitch
- [x] Publication-grade `README.md` with full measured performance, architecture diagram, and quickstart instructions.
- [x] Comprehensive `MODEL_CARD.md` with empirical test metrics ($N=391$), calibration, ethical considerations, and artifact hashes.
- [x] Verified `DATA_CARD.md` with MetaGenoPolis v16.0 provenance, sample audit tables, and exclusion criteria.
- [x] Interactive demonstration script `docs/DEMO_WALKTHROUGH.md` for live testing of all three pre-loaded demo profiles.
- [x] Hackathon pitch presentation package `reports/pitch_presentation.md` with executive summary, technical innovations, and clinical roadmap.
- [x] All 16 prompts (00 through 15) complete and verified.

---

## 3. Requirement-to-Task-to-Test Traceability Matrix

| Requirement ID | Description | Owning Phase | Implementation Path | Verification Test |
| :--- | :--- | :--- | :--- | :--- |
| **FR-LAND-01..04** | Educational landing & stages | Prompt 09, 13 | `content/education/`, `app/Home.py` | `tests/test_content.py`, AppTest |
| **FR-SYM-01..05** | Sourced symptom rule engine | Prompt 09 | `src/crc_analyst/symptoms/` | `tests/test_symptoms.py` |
| **FR-MIC-01..04** | Microbiome CSV upload handling | Prompt 08, 13 | `src/crc_analyst/inference/` | `tests/test_inference.py` |
| **FR-VAL-01..04** | Strict validation & error codes | Prompt 08 | `src/crc_analyst/inference/validator.py` | `tests/test_inference.py` |
| **FR-INF-01..05** | Model inference & calibration | Prompt 04, 06, 08 | `src/crc_analyst/models/` | `tests/test_model_a.py`, `test_final_eval.py` |
| **FR-XAI-01..04** | Linear XAI & GTDB mapping | Prompt 07 | `src/crc_analyst/xai/` | `tests/test_xai.py` (fidelity check) |
| **FR-REP-01..05** | Report builder & questions | Prompt 11 | `src/crc_analyst/report/` | `tests/test_report.py` |
| **FR-ASST-01..06** | Hybrid assistant & safety | Prompt 12 | `src/crc_analyst/assistant/` | `tests/test_assistant.py` (mock LLM) |
| **FR-UI-01..05** | Streamlit UI & demo profiles | Prompt 13 | `app/` | Streamlit AppTest, contrast check |
| **NFR-SEC-01..04** | Threat model & sanitization | Prompt 08, 14 | `src/crc_analyst/inference/` | Security unit tests |
| **NFR-PRIV-01..03** | Data minimization & volatility | Prompt 10, 12 | `src/crc_analyst/agent/session.py` | Memory purge tests |
| **NFR-A11Y-01..03** | WCAG AA contrast compliance | Prompt 13 | `DESIGN.md`, `.streamlit/config.toml` | `scripts/check_contrast.py` |
| **NFR-REP-01..03** | Reproducibility & checksums | Prompt 01, 14 | `scripts/check_env.py` | Checksum verification |
| **NFR-CLOUD-01..03** | Kaggle cloud training & safeguards | Prompt 03A | `scripts/kaggle_*.py`, `kaggle/` | `scripts/verify_artifacts.py` |
| **SCI-01..06** | Anti-leakage, CV & test lock | Prompt 02, 03, 06 | `src/crc_analyst/splits/test_lock.py` | `tests/test_splits.py` |

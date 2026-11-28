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
    P02 -->|CLAUDE REVIEW GATE| P03["Prompt 03: Splits & Evaluation Protocol"]
    P03 -->|CLAUDE REVIEW GATE| P04["Prompt 04: Baseline Model A"]
    P04 --> P05["Prompt 05: Model B & Comparators"]
    P05 -->|CLAUDE REVIEW GATE| P06["Prompt 06: Calibration & Test Lock"]
    P06 --> P07["Prompt 07: Explainable AI & XAI"]
    P06 --> P08["Prompt 08: Inference Engine"]
    P01 -.-> P09["Prompt 09: Symptom Rules & Education"]
    P08 --> P10["Prompt 10: Deterministic Agent"]
    P09 --> P10
    P07 --> P11["Prompt 11: Final Report & Questions"]
    P10 --> P11
    P09 --> P12["Prompt 12: Hybrid Assistant Router"]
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

### [NOT STARTED] Prompt 02 — Raw Dataset Audit, Exclusions, Annotations & Matrix
- [ ] Prerequisite: Prompt 01 passed; C-extension environment unblocked.
- [ ] **CLAUDE REVIEW GATE:** Audit must be accepted before Prompt 03.
- [ ] Inspect metadata workbook sheets, legend, header types, and column mappings.
- [ ] Audit abundance TSV: sample columns, MSP rows, zero fraction, per-sample sums.
- [ ] Verify exact join between metadata sample IDs and abundance TSV columns.
- [ ] Investigate abundance measurement semantics from official documentation.
- [ ] Cross-tabulate `excluded` vs. `to_exclude` and document exclusion reasons.
- [ ] Audit demographic missingness (age, gender, BMI) by class and cohort.
- [ ] Identify repeated participants and evaluate single-class cohorts.
- [ ] Build aligned analysis matrix: `data/processed/analysis_matrix.parquet`.
- [ ] Save `sample_metadata.csv`, `feature_annotations.csv`, and `adenoma_metadata.csv`.
- [ ] Deliver `reports/data_audit_report.md` and `reports/data_audit_summary.json`.

---

### [NOT STARTED] Prompt 03 — Participant/Cohort-Aware Splits & Preprocessing Design
- [ ] Prerequisite: Prompt 02 accepted (`D-005` accepted).
- [ ] **CLAUDE REVIEW GATE:** Splits protocol must be approved before Prompt 04.

---

### [NOT STARTED] Prompt 04 — Baseline Model A (Microbiome Only)
- [ ] Prerequisite: Prompt 03 approved; test lock active.

---

### [NOT STARTED] Prompt 05 — Model B (Demographics) & Optional Comparator
- [ ] Prerequisite: Prompt 04 passed review.
- [ ] **CLAUDE REVIEW GATE:** Model selection decision before Prompt 06.

---

### [NOT STARTED] Prompt 06 — Calibration, Uncertainty, Threshold & Locked Final Evaluation
- [ ] Prerequisite: Prompt 05 reviewed and model selected.
- [ ] **STAGE A (Freeze):** Configuration locked; stop and wait for human command: `"PROCEED TO FINAL TEST"`.
- [ ] **STAGE B (Locked Evaluation):** Single unlock logged; final metrics computed.

---

### [NOT STARTED] Prompt 07 — Explainable AI, Taxonomy Mapping & Evidence Artifacts
- [ ] Prerequisite: Prompt 06 complete.

---

### [NOT STARTED] Prompt 08 — Inference Service, Schema Validation & Packaging
- [ ] Prerequisite: Prompt 06 complete.

---

### [NOT STARTED] Prompt 09 — Medical Educational Content & Symptom Guidance Module
- [ ] Prerequisite: Prompt 01 complete (can run in parallel with training).

---

### [NOT STARTED] Prompt 10 — Deterministic Assessment Agent & State Machine
- [ ] Prerequisite: Prompts 08 and 09 complete.

---

### [NOT STARTED] Prompt 11 — Final Report Generation & Contextual Suggested Questions
- [ ] Prerequisite: Prompts 07, 08, 09, 10 complete.

---

### [NOT STARTED] Prompt 12 — Offline FAQ & Optional LLM API Routing
- [ ] Prerequisite: Prompts 09 and 11 complete.

---

### [NOT STARTED] Prompt 13 — Full Streamlit UI Design & Implementation
- [ ] Prerequisite: Prompts 08–12 complete.

---

### [NOT STARTED] Prompt 14 — E2E Integration, Security, Failure Paths & Deployment
- [ ] Prerequisite: Prompt 13 complete.

---

### [NOT STARTED] Prompt 15 — Demo, README, Model Card, Limitations & Pitch
- [ ] Prerequisite: Prompt 14 complete.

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
| **SCI-01..06** | Anti-leakage, CV & test lock | Prompt 02, 03, 06 | `src/crc_analyst/splits/test_lock.py` | `tests/test_splits.py` |

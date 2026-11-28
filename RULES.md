# Scientific Integrity, Engineering, and Governance Rules — RULES.md

**Document ID:** RUL-001  
**Project:** CRC Analyst  
**Authority:** Mandatory and Binding on all human contributors and autonomous AI agents  
**Status:** ACTIVE  
**Last Updated:** 2026-11-28  

---

## 1. Scientific Integrity and Anti-Leakage Rules

### Rule SCI-01: Zero Data Leakage Across Partitions
- Preprocessing transformations (including feature selection, prevalence filtering, imputers, scalers, and log transformations) must be fitted **strictly inside training folds**.
- Under no circumstances shall global statistics (mean, variance, prevalence, min/max) derived from the entire dataset be used to transform training or test partitions.
- Automated tests must assert that transformation estimators are fitted on training indices only.

### Rule SCI-02: Untouched Final Test Set & Test-Lock Mechanism
- The designated final test set must remain completely unseen during model selection, candidate evaluation, hyperparameter tuning, probability calibration, and threshold selection.
- Access to the final test partition requires calling `src/crc_analyst/splits/test_lock.py:unlock(reason)`. Each invocation appends an immutable, timestamped record to `reports/test_lock.json`.
- The default test loader must raise a runtime error if accessed without an active, logged unlock authorization.
- Any tuning performed after inspecting test set performance constitutes a fatal breach of protocol. If redesign occurs after test exposure, it must be explicitly disclosed in `MODEL_CARD.md` that the test partition is no longer untouched.

### Rule SCI-03: Participant-Aware and Cohort-Aware Partitioning
- Individuals with multiple longitudinal or replicated samples must have all associated samples allocated to the **same** partition. Cross-partition participant leakage is prohibited.
- Model performance must be evaluated across cohorts to identify dataset-specific batch effects.
- In single-class cohorts, ROC-AUC is undefined; the agent must report class-specific metrics (sensitivity or specificity) with exact sample counts and explicit limitations.
- Internal cohort-held-out validation within MetaGenoPolis must never be mischaracterized as independent external clinical validation.

### Rule SCI-04: Prohibition Against Fabricated or Unverified Metrics
- No metric, score, count, or performance estimate may be reported in documentation, presentations, or UI code unless it has been computed from real execution logs.
- Prior to programmatic execution:
  - Dataset counts must be explicitly documented as `"reported, not verified"`.
  - Model metrics must be documented as `"not yet measured"`.
- Synthetic or fixture data used for testing must be labeled `FIXTURE` in uppercase and never displayed as model predictions.

---

## 2. Clinical and Ethical Boundaries

### Rule CLI-01: Absolute Prohibition of Diagnostic Claims
- CRC Analyst is an investigational research prototype. The system must never assert, imply, or suggest that it provides a clinical diagnosis of colorectal cancer, adenomas, or any other disease.
- Results must be framed using neutral classification semantics: `"CRC-associated"`, `"healthy-like"`, or `"inconclusive"`.

### Rule CLI-02: "Healthy-like" Non-Exclusion Mandate
- The system must prominently display across all user interfaces and reports:
  > **A "healthy-like" result does not rule out the presence of colorectal cancer.**
- Healthy-like results reflect microbial abundance patterns in training cohorts and cannot supersede colonoscopy, biopsy, or medical evaluation.

### Rule CLI-03: Independence of Assessment Pathways
- The Symptom Guidance Module and Microbiome Profile Module must remain entirely independent.
- Symptoms must not gate microbiome inference. Absence of symptoms must never prevent a user from analyzing a profile.
- Self-reported symptoms must never be injected as features into the microbiome machine learning model unless trained and evaluated on an independent, dual-annotated dataset.

### Rule CLI-04: Prohibition of Combined Synthetic Risk Scores
- The final report and UI must never generate, display, or imply a composite or combined "overall risk score" combining symptoms and microbiome classifications.

### Rule CLI-05: Authoritative Medical Sourcing
- All educational statements regarding CRC biology, staging, screening age, or red-flag symptoms must cite verified source IDs registered in `content/sources.yaml`.
- Any symptom rule lacking active clinician review or verifiable citation must be assigned status `PENDING_VERIFICATION` and disabled in production.

---

## 3. Code Quality, Architecture, and Testing Standards

### Rule COD-01: Modular Package Architecture
- All reusable business logic, ML pipelines, and data handling must reside in `src/crc_analyst/`.
- The presentation layer (`app/`) must remain lightweight, delegating computation to the core library and state machine.
- Direct ML model invocation or hardcoded business metrics inside Streamlit UI files is strictly forbidden.

### Rule COD-02: Type Safety and Data Contracts
- Core domain entities, validation outputs, inference results, and explanations must use typed, immutable dataclasses or Pydantic models.
- All functions must include Python type annotations.

### Rule COD-03: Deterministic Reproducibility
- All stochastic operations (data splitting, cross-validation, model training, bootstrapping) must accept an explicit `seed` parameter (default `42`) specified in `configs/evaluation.yaml`.
- Re-running the pipeline with the identical seed must produce bit-for-bit identical split manifests and model artifacts.

### Rule COD-04: Automated Testing Expectations
- Code contributions must be accompanied by automated unit and integration tests under `tests/`.
- Release gates require:
  - 100% passing test suites (`pytest`).
  - Linting compliance (`ruff check`).
  - Zero numerical fidelity failures in XAI decomposition ($| \Delta | \le 10^{-6}$).
  - Full contrast compliance verification (`scripts/check_contrast.py`).

---

## 4. Security, Secrets, and Privacy Standards

### Rule SEC-01: Absolute Prohibition of Raw Data and Secret Commits
- Raw datasets (`data/raw/`) must be gitignored and never committed to version control.
- API keys, credentials, and tokens must never appear in code, commit messages, or documentation. All secrets must be loaded via environment variables (`.env`).

### Rule SEC-02: Health Data Minimization & Zero Persistence
- Uploaded user profiles must be processed entirely in volatile memory and purged immediately upon session reset.
- No personal health identifiers (names, dates of birth, contact details) may be collected or persisted.

### Rule SEC-03: Robust Input Sanitization
- All uploaded CSVs must undergo strict validation before model processing.
- Input parsing must protect against spreadsheet formula injection (`=`, `+`, `-`, `@`).
- File uploads are capped at 10 MB.

### Rule SEC-04: LLM API Isolation and Consent
- The optional external LLM assistant is disabled by default (`LLM_ENABLED=false`).
- External network requests require explicit runtime user consent.
- Raw microbiome abundance matrices and personal identifiers must never be dispatched to third-party LLMs.

---

## 5. Traceability and Change Control

### Rule TRC-01: Claim Traceability Mandate
- Every quantitative claim, performance metric, or scientific conclusion presented in `README.md`, UI pages, or pitch presentations must trace directly to a reproducible artifact file located in `reports/` or `models/`.

### Rule TRC-02: Living Documentation Maintenance
- Agents must update `MEMORY.md`, `TASKS.md`, `DECISIONS.md`, and `CHANGELOG.md` upon the successful execution of each task.
- Unresolved discrepancies or blocked conditions must be recorded immediately rather than bypassed.

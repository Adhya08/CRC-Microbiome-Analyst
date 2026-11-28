# Architectural and Governance Decision Records — DECISIONS.md

**Document ID:** DEC-001  
**Project:** CRC Analyst  
**Authority:** Architectural Decision Records (ADRs)  
**Status:** LIVING RECORD  
**Last Updated:** 2026-11-28  

---

## Index of Architectural Decision Records

| ID | Title | Status | Date |
| :--- | :--- | :--- | :--- |
| **D-001** | Streamlit as Default MVP User Interface Stack | **ACCEPTED** | 2026-11-28 |
| **D-002** | Python Package Structure: `src/crc_analyst/` with Decoupled `app/` | **ACCEPTED** | 2026-11-28 |
| **D-003** | Symptom Module Implemented as Deterministic Reviewed Rule Engine | **ACCEPTED** | 2026-11-28 |
| **D-004** | Independent Routes and Absolute Prohibition of Combined Risk Score | **ACCEPTED** | 2026-11-28 |
| **D-005** | Sample Exclusion Policy: `to_exclude` vs. `excluded` Handling | **ACCEPTED** | 2026-11-28 |
| **D-006** | Final Test Set Evaluation Strategy | **PROPOSED (FOR REVIEW)** | 2026-11-28 |
| **D-007** | Optional LLM Assistant: Disabled by Default with Explicit Consent | **ACCEPTED** | 2026-11-28 |
| **D-008** | Search Engine Crawling Strategy and `robots.txt` Deployment Plan | **ACCEPTED** | 2026-11-28 |
| **D-009** | Hackathon Regulatory and Submission Compliance Check | **PENDING USER CHECK** | 2026-11-28 |
| **D-010** | Native Workspace Rule Mechanism in Antigravity | **ACCEPTED (VERIFIED)** | 2026-11-28 |
| **D-011** | Cryptographic Test-Set Lock File Mechanism | **ACCEPTED** | 2026-11-28 |
| **D-012** | Input CSV Specification: Single-Row-Per-Profile Contract | **PROPOSED** | 2026-11-28 |
| **D-013** | Windows Smart App Control (SAC) Impact on Python C-Extensions | **RECORDED / BLOCKED** | 2026-11-28 |
| **D-014** | Processed Dataset Gitignore Policy and Cryptographic Manifest | **PROPOSED** | 2026-11-28 |
| **D-015** | Kaggle Cloud Training as Remote Execution Environment | **ACCEPTED** | 2026-11-28 |
| **D-016** | Kaggle Hardware Allocation: CPU Default, GPU Restricted to Comparators | **PROPOSED** | 2026-11-28 |
| **D-017** | Pinned Inference Environment & Portable Model Export (Prompt 08-K) | **PROPOSED** | 2026-11-28 |

---

## Detailed Records

### D-001: Streamlit as Default MVP User Interface Stack
- **Status:** ACCEPTED
- **Context:** The hackathon requires a responsive, trustworthy, and functional web prototype within a 24-hour sprint. Building a decoupled JavaScript SPA (React/Vite) introduces unnecessary build orchestration and deployment friction.
- **Alternatives Considered:** 
  1. FastAPI + React/Vite frontend (high overhead, multiple servers, state synchronization complexity).
  2. Streamlit multi-page application (pure Python, native state management, rapid deployment).
- **Rationale:** Streamlit allows all core data models, validation routines, and visualization components to be shared directly between backend modules and the UI without serialization boilerplate.
- **Consequences:** Streamlit multi-page app will live in `app/Home.py` and `app/pages/`. Direct model execution inside UI files is strictly prohibited; UI calls state machine tools.

---

### D-002: Python Package Structure: `src/crc_analyst/` with Decoupled `app/`
- **Status:** ACCEPTED
- **Context:** To ensure long-term testability and avoid monolithic scripting, core data handling, model training, and inference logic must be packaged as an importable library.
- **Alternatives Considered:** Flat root directory scripts vs. formal `src/` layout.
- **Rationale:** Standard `src/` layout prevents accidental imports of uninstalled local code, cleanly separates offline training from online inference, and allows `pip install -e .`.
- **Consequences:** All core logic resides under `src/crc_analyst/` (`data`, `splits`, `models`, `xai`, `inference`, `symptoms`, `content`, `report`, `assistant`). UI resides in `app/`.

---

### D-003: Symptom Module Implemented as Deterministic Reviewed Rule Engine
- **Status:** ACCEPTED
- **Context:** User requirements include a symptom guidance journey. Training an ML model on symptoms without gold-standard clinical training datasets is statistically invalid and medically unsafe.
- **Alternatives Considered:**
  1. Train an ad-hoc ML symptom classifier (rejected: clinical hallucination risk, lack of paired training data).
  2. LLM-driven freeform chat diagnosis (rejected: medical hallucination, untestable variability).
  3. Deterministic clinical rule engine linking symptoms to authoritative guidelines (selected).
- **Rationale:** Deterministic rules (`content/symptom_rules.yaml`) backed by verified clinical guidelines (e.g., NICE, NCI, CDC) ensure 100% predictable, auditable, and safe guidance with urgent-care escalation.
- **Consequences:** No probability or "risk score" will ever be emitted from symptoms. Absence of symptoms will explicitly state that cancer is not ruled out.

---

### D-004: Independent Routes and Absolute Prohibition of Combined Risk Score
- **Status:** ACCEPTED
- **Context:** The application supports both a symptom questionnaire and a microbiome profile upload.
- **Alternatives Considered:** Combining symptom severity with model probability into a single aggregate "CRC Risk Score".
- **Rationale:** Combining uncalibrated or independently evaluated outputs from disparate domains without empirical joint training creates mathematically meaningless, clinically dangerous numbers.
- **Consequences:** The two routes are completely decoupled. Symptoms do not gate microbiome analysis. No composite score will ever be computed or displayed.

---

### D-005: Sample Exclusion Policy: `to_exclude` vs. `excluded` Handling
- **Status:** ACCEPTED (AUDIT ACCEPTED by User on 2026-11-28)
- **Context:** In MetaGenoPolis V16.0, metadata contains two separate flags: `excluded` (105 samples, experimental contamination) and `to_exclude` (202 samples, broader quality flag including contamination, read counts < 1M, mapping < 70%, pediatric patients < 18 yrs, and longitudinal post-surgery repeat samples `t2`).
- **Policy Decision:** Exclude all samples with `to_exclude == 'yes'`. Adenoma samples (211 pre-exclusion, 185 post-exclusion) are preserved independently in `data/processed/adenoma_metadata.csv` and strictly excluded from the binary analysis matrix.
- **Accepted Binary Cohort:** Yields exactly 1,953 binary adult samples (897 CRC, 1,056 Healthy).
- **Mandatory Caveats Recorded:**
  1. *Caveat A (Technical QC Limitation):* The model is trained on dataset-QC-passed samples only (high read depth >= 1M, gut catalog mapping >= 70%). Because the production web application accepts processed abundance CSVs and cannot independently verify raw read-depth or mapping quality, this must be explicitly documented as a clinical limitation in model cards and report disclaimers.
  2. *Caveat B (Intended Use):* Intended use is strictly restricted to adults aged 18 and over. Pediatric samples (< 18 yrs) were excluded due to distinct developmental microbiome profiles.
  3. *Caveat C (Post-Surgery Exclusion):* All 28 post-surgery longitudinal repeat samples (`timepoint == 't2'`) in `PRJDB4176` are excluded. The model reflects baseline pre-treatment microbiota and does not evaluate post-surgical anatomical resections.

---

### D-006: Final Test Set Evaluation Strategy
- **Status:** PROPOSED (SUBMITTED FOR CLAUDE REVIEW GATE)
- **Context:** Standard random train/test splits risk serious data leakage due to participant repeat profiles and cohort-level batch effects. Furthermore, two cohorts from India (`PRJNA397112`: 74 healthy controls, 0 CRC; `PRJNA531273`: 11 CRC, 0 healthy controls) cannot support within-cohort ROC-AUC, and holding out "India" as a geographic test unit perfectly confounds disease outcome with study batch ($r=1.00$).
- **Alternatives Evaluated:**
  1. *Stratified Random Split (rejected):* Leaks identical participant microbiome baselines and fails to test cross-cohort robustness.
  2. *Leave-One-Cohort-Out (LOCO) Only (rejected as sole primary):* Single-class cohorts cannot compute ROC-AUC; tiny cohorts (Hannigan CAN with 1 CRC, 2 healthy) introduce wild variance.
  3. *Hierarchical Stratified Group Holdout & CV (ACCEPTED RECOMMENDATION):*
     - **Primary Internal Standard:** 80% Development partition (1,562 samples: 718 CRC, 844 healthy) with 5-fold Stratified Group Cross-Validation, preserving participant groups (`group_id = study_accession + "_" + individual_id`). Dedicated 20% untouched Test partition (391 samples: 179 CRC, 212 healthy) locked under `reports/test_lock.json` until Prompt 06 Stage B.
     - **Single-Class India Protocol:** Forbids calculating combined ROC-AUC over India. Evaluates `PRJNA397112` for Specificity only ($N=74$) and `PRJNA531273` for Sensitivity only ($N=11$).
     - **Secondary Benchmark:** Leave-One-Cohort-Out over the 11 multi-class cohorts with $\ge 10$ samples per class to evaluate inter-study generalization.
- **Consequences:** All model selection, tuning, and calibration in Prompts 04–06A operate strictly on development folds with zero test row exposure. Physical `dev-data` package verified to contain 0 test rows. Model training is blocked until Claude formally reviews and approves this decision.

---

### D-007: Optional LLM Assistant: Disabled by Default with Explicit Consent
- **Status:** ACCEPTED
- **Context:** An LLM can help rephrase complex microbiological explanations or answer general educational questions, but introduces privacy risks if health data is sent externally.
- **Alternatives Considered:** Always-on LLM vs. completely offline FAQ vs. hybrid approach.
- **Rationale:** A hybrid router satisfies privacy and reliability: local FAQ and report handlers answer deterministically without external calls. An external LLM API is available only as an optional fallback when explicitly enabled and consented to by the user.
- **Consequences:** `LLM_ENABLED=false` by default. Zero raw microbiome data or PII will ever be passed to external LLM prompts.

---

### D-008: Search Engine Crawling Strategy and `robots.txt` Deployment Plan
- **Status:** ACCEPTED
- **Context:** Research prototypes should not be indexed by public search engine crawlers, which could mislead patients searching for clinical diagnostic tools.
- **Alternatives Considered:** No `robots.txt` vs. restrictive `robots.txt`.
- **Rationale:** Disallowing crawling via `robots.txt` signals to legitimate web search engines not to index prototype routes.
- **Consequences:** A template `robots.txt` is created. Deployed servers (Prompt 14) must serve this file at `/robots.txt` and verify the HTTP 200 response. Note: `robots.txt` is not an authentication or access-control barrier.

---

### D-009: Hackathon Regulatory and Submission Compliance Check
- **Status:** PENDING USER CHECK
- **Context:** The project is prepared for *"13th Protocol: An AI Hackathon"*. Hackathon rules regarding pre-event coding, allowable open-source libraries, team sizes, and final submission artifacts must be formally checked.
- **Status Note:** No local hackathon rule documentation was found in the workspace. Marked as PENDING USER CHECK. The user is advised to confirm competition rules before proceeding to implementation.

---

### D-010: Native Workspace Rule Mechanism in Antigravity
- **Status:** ACCEPTED (VERIFIED)
- **Context:** Prompt 00 mandates checking what native workspace-rule mechanism the current Antigravity environment supports.
- **Evidence & Verification:** Verified directly via `C:\Users\adhya\.gemini\antigravity\builtin\skills\agy-customizations\docs\rules.md`. Antigravity natively loads `AGENTS.md` (and `GEMINI.md`) placed at the repository root and parent directories as hierarchical, always-on workspace rules. Standalone `AGENTS.md` does not require frontmatter and has a 24 KB size cap.
- **Consequences:** `AGENTS.md` serves as the authoritative active rule file for Antigravity agents in this repository.

---

### D-011: Cryptographic Test-Set Lock File Mechanism
- **Status:** ACCEPTED
- **Context:** To enforce scientific integrity and prevent test-set tuning, the test partition must be locked against accidental access.
- **Rationale:** An explicit software lock (`src/crc_analyst/splits/test_lock.py` backed by `reports/test_lock.json`) will enforce that test data can only be loaded if an explicit `unlock(reason)` call is logged.
- **Consequences:** Model training scripts will only ever receive training and validation folds. Peeking at test data without logging will trigger an exception.

---

### D-012: Input CSV Specification: Single-Row-Per-Profile Contract
- **Status:** PROPOSED
- **Context:** Real-world laboratory microbiome reports arrive in varied formats. A single standardized input contract is necessary for robust inference.
- **Proposed Specification:** One row per submitted profile, with exact MSP column headers matching the trained model feature schema, non-negative floating-point values, and optional demographic headers.
- **Consequences:** Specified in `docs/INPUT_CONTRACT.md` and enforced in Prompt 08.

---

### D-013: Windows Smart App Control (SAC) Impact on Python C-Extensions
- **Status:** RECORDED / BLOCKED ON HOST
- **Context:** During Prompt 01 and Prompt 02-R1 environment verification on Windows 11, Windows Defender Code Integrity blocked the loading of unsigned C-extension DLLs (`.pyd`) from packages such as NumPy Random, SciPy (`_stats_pythran`), and Scikit-learn, throwing:
  ```text
  ImportError: DLL load failed while importing _stats_pythran: An Application Control policy has blocked this file.
  ```
- **Underlying Cause:** Smart App Control (SAC) is active in Enforced mode (`VerifiedAndReputablePolicyState: 1`, `UsermodeCodeIntegrityPolicyEnforcementStatus: 2`). Standard PyPI binary wheels are not Authenticode code-signed.
- **Consequences & Safe Execution Options:**
  1. *Operating System Security Policy:* Operating system security features (Smart App Control, Windows Defender Application Control) must NOT be disabled.
  2. *Safer Alternatives for ML Execution:*
     - **Option 1 (Primary):** Kaggle Cloud Remote Execution (ACCEPTED per `D-015`). Model training and evaluation run on Kaggle Linux environment; local machine builds, packages, ingests, and verifies.
     - **Option 2:** WSL2 (Windows Subsystem for Linux, Ubuntu). PyPI Linux binary `.so` wheels are not subject to Windows WDAC DLL policy.
     - **Option 3:** Dev Container / Docker on Linux.
  3. *Inference & App Impact:* Training no longer depends on the local Smart App Control issue. However, local inference and Streamlit deployment still require a working environment: either via WSL2/container or via the portable pure-Python JSON model export (`D-017`). Pure Python routines, configuration loaders, data auditing, OpenPyXL, PyArrow, and Pytest suites continue to execute locally with 100% determinism.

---

### D-014: Processed Dataset Gitignore Policy and Cryptographic Manifest
- **Status:** PROPOSED
- **Context:** Large processed data files (`analysis_matrix.parquet` is 7.4 MB, `sample_metadata.csv` is 603 KB) should not bloat Git commit history or risk repository drift.
- **Policy Specification:**
  1. `data/processed/*.parquet` and `data/processed/*.csv` are ignored by `.gitignore`.
  2. All processed artifacts are generated deterministically by `python -m crc_analyst.data_audit` from immutable raw files.
  3. Verifiable reproducibility is maintained by committing cryptographic SHA-256 manifests in `data/processed_manifest/checksums.json`.
- **Consequences:** Prior commit history remains untouched (no history rewrite); future generated processed matrices are gitignored and validated against `data/processed_manifest/checksums.json`.

---

### D-015: Kaggle Cloud Training as Remote Execution Environment
- **Status:** ACCEPTED
- **Context:** Due to Windows 11 Smart App Control (SAC) blocking unsigned C-extension DLLs on the host (`D-013`), standard Python scientific libraries (`scipy`, `sklearn`, `xgboost`) cannot load their compiled binaries locally without disabling OS security features. To maintain strict scientific integrity, avoid bypassing OS security, and provide reproducible high-compute capability, an optional cloud execution pipeline is required for Prompts 04–06.
- **Alternatives Considered:**
  1. *Host OS Security Downgrade:* Disabling Smart App Control or modifying Windows Defender Code Integrity policies (REJECTED; violates standing project security rules).
  2. *WSL2 / Local Linux Container:* Valid and supported, but requires user virtualization prerequisites and local compilation time.
  3. *Kaggle Cloud via Official CLI:* Accepted. Provides official Kaggle CLI automation, standard Linux container environment, 4 CPU cores, 30 GB RAM (unlimited quota, zero GPU spend for standard Scikit-learn), optional Nvidia T4/P100 GPUs (for GPU-accelerated comparators like XGBoost), and zero-cost reproducible batch execution.
- **Scientific Safeguards & Verification Enforced:**
  1. *Zero Test-Set Peeking:* The Kaggle dataset staging script (`scripts/kaggle_prepare_dataset.py`) strictly excludes all samples belonging to the locked final test partition (`split == 'test'`). Only development folds (`train` and `val`) are uploaded.
  2. *Identical Splits:* Kaggle pipelines use the exact participant-aware and cohort-aware split manifests generated in Prompt 03 (`reports/splits/split_manifest.csv`). No random re-splitting is permitted.
  3. *Dual Artifact Export:* Cloud training exports standard Scikit-learn `.joblib` pipelines AND pure JSON model weights/feature schemas (`model_a_weights.json`, `feature_schema.json`). This ensures that local inference on Windows can execute in pure Python without needing native C-extensions if SAC remains enforced.
  4. *Cryptographic Verification:* All downloaded model weights, metrics, and logs must match SHA-256 hashes registered in `training_manifest.json` prior to ingestion into `models/`.
- **Consequences:** Offline model training for Prompts 04–06 can execute seamlessly via `kaggle kernels push/status/output` or locally in WSL2. Runtime inference in Prompts 08–14 remains 100% functional locally on Windows via dual pure-Python JSON model loading.

---

### D-016: Kaggle Hardware Allocation: CPU Default, GPU Restricted to Comparators
- **Status:** PROPOSED
- **Context:** Scikit-learn Logistic Regression (Model A baseline) and Random Forest are inherently CPU models. Running them on a GPU does not accelerate training and introduces non-deterministic execution kernels.
- **Policy:** Kaggle execution sessions default to CPU (4 cores, 30 GB RAM). GPU acceleration (Nvidia T4/P100) is permitted strictly and only for an optional GPU-capable comparator (e.g. XGBoost/LightGBM per Prompt 05-K), never for Model A. Model A results must remain 100% deterministic and aligned with the CPU inference environment.
- **Consequences:** `enable_gpu: false` remains default in `kernel-metadata.json`. Any GPU run must be documented with an explicit comparison confirming CPU equivalence.

---

### D-017: Pinned Inference Environment & Portable Model Export (Prompt 08-K)
- **Status:** PROPOSED
- **Context:** To ensure long-term inference reliability and prevent version drift between training on Kaggle and inference locally or in deployment:
- **Policy:**
  1. The inference environment must pin the exact `scikit-learn`, `numpy`, and `pandas` versions recorded in `kaggle_env.json` (`requirements-inference.txt`).
  2. Model loaders will verify or warn loudly if installed library versions differ from training provenance.
  3. Under Prompt 08-K, an optional portable model export will serialize the linear model pipeline to pure JSON/NPZ (ordered feature IDs, prevalence filter mask, CLR/pseudocount parameters, coefficients, intercept, calibrator, thresholds), accompanied by a pure-Python predictor and equivalence test.
- **Consequences:** Enables local Windows runtime inference without binary C-extension dependencies, resolving `D-013` for application serving.

---

### D-018: Model Selection for Deployment: Recommendation of Model A over Model B
- **Status:** PROPOSED (SUBMITTED FOR CLAUDE REVIEW GATE)
- **Context:** In Prompt 05-K, controlled experiments evaluated Model A (Microbiome L1 Logistic), Model B (Microbiome + Audited Demographics: Age, Gender, BMI), Demographics-Only, and Random Forest on identical development folds and matched complete-case subsets.
- **Empirical Findings:**
  1. *Full Development Set (N=1,562):* Model A ROC-AUC = 0.7222; Model B ROC-AUC = 0.7356 (+0.0134); Demographics Only = 0.6128; Random Forest = 0.8438.
  2. *Matched Complete Cases (N=1,377):* Model A ROC-AUC = 0.7368; Model B ROC-AUC = 0.7406 (+0.0038, negligible lift).
  3. *Whole-Cohort Demographic Missingness:* In cohort PRJNA763023, 100% of samples (160 development samples) completely lack age, gender, and BMI. Imputation on this cohort risks shortcut learning.
- **Selection Policy & Recommendation:**
  - Recommend selecting **Model A** as the primary locked clinical diagnostic model.
  - *Rationale:* Model A requires only stool microbiome profiling data, eliminating clinical intake friction, missing demographic errors, and imputation bias. Its linear coefficients map directly to GTDB taxonomic units without multi-modal interaction artifacts, ensuring high-fidelity explanations (Prompt 07-K).
  - Model B is preserved in `models/dev/model_b_dev.joblib` as a validated secondary pipeline for complete clinical records.
- **Consequences:** Stage A calibration and Stage B locked final test evaluation in Prompt 06-K will proceed with Model A upon review acceptance.


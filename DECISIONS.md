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
| **D-005** | Sample Exclusion Policy: `to_exclude` vs. `excluded` Handling | **PROPOSED** | 2026-11-28 |
| **D-006** | Final Test Set Evaluation Strategy | **PENDING DATA AUDIT** | 2026-11-28 |
| **D-007** | Optional LLM Assistant: Disabled by Default with Explicit Consent | **ACCEPTED** | 2026-11-28 |
| **D-008** | Search Engine Crawling Strategy and `robots.txt` Deployment Plan | **ACCEPTED** | 2026-11-28 |
| **D-009** | Hackathon Regulatory and Submission Compliance Check | **PENDING USER CHECK** | 2026-11-28 |
| **D-010** | Native Workspace Rule Mechanism in Antigravity | **ACCEPTED (VERIFIED)** | 2026-11-28 |
| **D-011** | Cryptographic Test-Set Lock File Mechanism | **ACCEPTED** | 2026-11-28 |
| **D-012** | Input CSV Specification: Single-Row-Per-Profile Contract | **PROPOSED** | 2026-11-28 |
| **D-013** | Windows Smart App Control (SAC) Impact on Python C-Extensions | **RECORDED / BLOCKED** | 2026-11-28 |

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
- **Status:** PROPOSED (AUDIT COMPLETE — PENDING CLAUDE REVIEW GATE)
- **Context:** In MetaGenoPolis V16.0, metadata contains two separate flags: `excluded` (105 samples, experimental contamination) and `to_exclude` (202 samples, broader quality flag including contamination, read counts < 1M, mapping < 70%, pediatric patients < 18 yrs, and longitudinal post-surgery repeat samples `t2`).
- **Audit Findings:** Prompt 02 verified that all 105 `excluded` samples are a strict subset of `to_exclude` (overlap = 105, diff = 0). The 97 additional exclusions in `to_exclude` comprise 22 pediatric samples (all from PRJNA397112), 28 post-surgery duplicate timepoints (PRJDB4176, `t2`), and low read depth / mapping failures.
- **Alternatives Considered:**
  1. Filter solely by `excluded` (CRC: 941, Healthy: 1,090, Adenoma: 204 — retains pediatric samples, post-surgery samples, and low-depth artifacts).
  2. Filter by `to_exclude` (CRC: 897, Healthy: 1,056, Adenoma: 185 — primary binary cohort: 1,953).
  3. Union of both flags (identical to `to_exclude`, exactly 202 excluded samples).
- **Recommendation:** Adopt Alternative 2 (`to_exclude == 'yes'`). It cleanly removes known biological confounders and technical artifacts without discarding valid adult pre-treatment profiles.
- **Consequences:** Once reviewed and accepted by Claude, `D-005` will transition to **ACCEPTED**, unlocking split generation in Prompt 03. All 211 adenoma samples remain strictly excluded from the binary training matrix.

---

### D-006: Final Test Set Evaluation Strategy
- **Status:** PENDING DATA AUDIT
- **Context:** Standard random train/test splits risk serious data leakage due to 46 repeated individuals (92 samples) and cohort-level batch effects.
- **Alternatives Considered:**
  1. Stratified random 80:20 split (rejected: cross-split participant leakage).
  2. Grouped stratified holdout (clusters individuals together).
  3. Leave-one-cohort-out / Cohort-held-out evaluation.
- **Rationale:** Final choice depends on the cohort-by-class distribution audited in Prompt 02. Single-class cohorts cannot support ROC-AUC.
- **Consequences:** Strategy will be formulated in Prompt 03 after reviewing Prompt 02 audit outputs.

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
- **Context:** During Prompt 01 environment verification on Windows 11, Windows Defender Code Integrity blocked the loading of unsigned C-extension DLLs (`.pyd`) from packages such as NumPy Random, Pandas, SciPy, and Scikit-learn, throwing `ImportError: DLL load failed while importing ...: An Application Control policy has blocked this file.`
- **Underlying Cause:** Smart App Control (SAC) is active in Enforced mode (`VerifiedAndReputablePolicyState: 1`, `UsermodeCodeIntegrityPolicyEnforcementStatus: 2`). Standard PyPI wheels are not Authenticode code-signed.
- **Consequences & Remediation:** Pure Python modules, configuration loading, cryptographic manifests, and test harnesses run successfully. To execute compiled machine learning C-extensions locally, the user must set Smart App Control to **Evaluation** or **Off** in Windows Security settings, or run inside WSL / a containerized environment.

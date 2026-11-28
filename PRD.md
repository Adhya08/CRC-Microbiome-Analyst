# Product Requirements Document (PRD) — CRC Analyst

**Document ID:** PRD-001  
**Project:** CRC Analyst (Colorectal Cancer Microbiome Research Prototype)  
**Event:** 13th Protocol: An AI Hackathon (24-Hour MVP)  
**Status:** PROPOSED / APPROVED FOR GOVERNANCE  
**Last Updated:** 2026-11-28  

---

## 1. Executive Summary and Product Scope

### 1.1 Purpose
CRC Analyst is an AI-guided computational biology research prototype designed to classify processed stool microbiome abundance profiles as **CRC-associated** or **healthy-like**, and to provide independent, evidence-backed educational guidance on colorectal cancer symptoms. The system couples statistical machine learning on human fecal metagenomic profiles with explainable AI (XAI) and a deterministic guidance agent.

### 1.2 Core Tenets & Safety Boundaries
1. **Research Prototype Only:** CRC Analyst is strictly an investigational research prototype. It does not provide clinical diagnoses, does not predict future cancer incidence, does not provide medical treatment recommendations, and is not a substitute for standard colorectal cancer screening (such as colonoscopy or fecal immunochemical tests).
2. **"Healthy-like" Never Rules Out Cancer:** A model classification of "healthy-like" reflects only microbial pattern similarity within the training dataset and must never be interpreted as clinical absence of disease.
3. **Two Independent Pathways:** 
   - **Route 1: Symptom Guidance Questionnaire:** Evaluates self-reported symptoms using reviewed, authoritative clinical decision rules (no untrained ML classifier, no synthetic risk score, no diagnostic claim).
   - **Route 2: Microbiome Profile Analysis:** Evaluates a laboratory-processed microbial abundance CSV profile using a trained, cross-validated machine learning model (Model A baseline; optional Model B with supported demographics).
4. **Strict Isolation Between Pathways:** Symptoms are **not** a gate to microbiome analysis, and absence of symptoms never precludes running microbiome inference. Self-reported symptoms **never** feed into the microbiome prediction model unless supported by training data and independently evaluated.
5. **No Combined Risk Score:** The final report presents symptom findings and microbiome predictions in distinct, non-overlapping sections. No synthetic or combined "overall cancer risk score" is generated.
6. **No Physical Sample Analysis:** CRC Analyst does not sequence stool or analyze biological specimens directly. It accepts exclusively digital, bioinformatics-processed taxonomic abundance matrices conforming to a defined schema.

---

## 2. User Journeys and System Architecture

### 2.1 Journey 1: Educational Exploration & Symptom Guidance
- **Entry Point:** Educational Landing Page detailing CRC biology, stages 0–IV (purely educational; the system never assigns or infers a user's stage), red-flag symptoms, and standard screening guidelines.
- **Workflow:** User selects the Symptom Guidance route, answers structured questions (symptoms, duration, age band, screening status, family history), and receives deterministic, source-attributed health guidance.
- **Escalation:** Severe or acute symptoms (e.g., unexplained rectal bleeding, persistent obstruction, involuntary weight loss) trigger immediate urgent-care escalation guidance verified against medical consensus.

### 2.2 Journey 2: Microbiome Profile Analysis
- **Entry Point:** Microbiome Assessment Route.
- **Workflow:** User uploads a digital CSV containing Metagenomic Species Pan-proteome (MSP) abundance signals.
- **Validation:** Strict syntactic, semantic, and scale validation. If invalid, precise error codes and remediation instructions are presented; model execution is completely blocked.
- **Inference & XAI:** Validated profiles are scored by the frozen Model A pipeline. Per-sample feature contributions are extracted in the transformed space, mapped to GTDB taxonomy annotations, and presented alongside confidence and limitations.

### 2.3 Journey 3: Final Report & Hybrid Assistant
- **Consolidated Report:** Displays separate panels for Symptom Findings (or "Not Performed"), Microbiome Analysis (or "Not Performed / Incompatible / Inconclusive"), verified taxonomic associations, dataset provenance, model version/hash, and clinical screening disclaimers. Printable to standard HTML.
- **Hybrid Assistant:** User can ask follow-up questions. Routing priority:
  1. *Safety Guardrail:* Escalates acute symptoms immediately.
  2. *Report Explanations:* Deterministic extraction from structured report outputs.
  3. *Curated Local FAQ:* Offline intent matching with confidence threshold against verified sources.
  4. *Optional External LLM:* Disabled by default; requires explicit user consent, strict data minimization (no raw health data), server-side keys only, and medical boundary enforcement.
  5. *Safe Fallback:* Standard disclaimer directing to qualified healthcare providers.

---

## 3. Functional Requirements

### 3.1 Educational Landing Page (FR-LAND)
- **FR-LAND-01:** System shall present clear educational content explaining CRC etiology, common risk factors, and screening modalities.
- **FR-LAND-02:** System shall describe CRC stages 0–IV for educational awareness only; the system must never classify, infer, or assign an individual patient's stage.
- **FR-LAND-03:** System shall explain the scientific premise and current experimental status of microbiome-based CRC research, clarifying laboratory dependency.
- **FR-LAND-04:** All medical educational assertions must cite verified source IDs registered in a centralized sources catalog.

### 3.2 Independent Symptom Guidance Module (FR-SYM)
- **FR-SYM-01:** System shall provide a structured symptom intake questionnaire collecting only necessary data (symptom presence, duration, age category, screening history, family history).
- **FR-SYM-02:** Symptom guidance must be driven entirely by a deterministic, reviewed rule engine (`content/symptom_rules.yaml`); no learned ML model or synthetic risk score shall be utilized.
- **FR-SYM-03:** System must incorporate urgent-care escalation rules that immediately highlight recommendations for prompt clinician evaluation upon detection of red-flag symptoms.
- **FR-SYM-04:** Every active rule must link to at least one authoritative, verified medical source ID. Rules lacking verification must remain inactive (`PENDING_VERIFICATION`).
- **FR-SYM-05:** Output must explicitly state: *"This assessment does not provide a diagnosis. The absence of symptoms does not rule out colorectal cancer."*

### 3.3 Microbiome Profile Upload & Input Handling (FR-MIC)
- **FR-MIC-01:** System shall accept user-uploaded microbiome profiles exclusively in standard CSV format conforming to the exact MSP feature schema.
- **FR-MIC-02:** Profile format must adhere to a single-row-per-profile layout with MSP IDs as column headers and non-negative numeric signals as values.
- **FR-MIC-03:** System shall allow optional demographic input (e.g., age, sex, BMI) only if the active, approved model incorporates and justifies demographic features.
- **FR-MIC-04:** System shall process uploaded profiles strictly in-memory during the active session; no raw user profile data shall be written to persistent disk storage by default.

### 3.4 Input Validation Engine (FR-VAL)
- **FR-VAL-01:** System shall validate file format, size (<= 10 MB), header structure, and encoding before parsing.
- **FR-VAL-02:** System shall verify that all required MSP feature IDs match the trained model's feature schema exactly. Extra, duplicate, or missing features must trigger explicit rejection codes.
- **FR-VAL-03:** System shall detect and reject non-numeric values, negative abundances, infinite/NaN entries, and potential CSV formula injection strings (e.g., cells starting with `=`, `+`, `-`, `@`).
- **FR-VAL-04:** System shall distinguish between genuine zero signals and missing data. Missing values must not be silently imputed with zeros unless explicitly specified by the dataset schema contract.

### 3.5 Predictive Model Inference (FR-INF)
- **FR-INF-01:** System shall execute inference using frozen scikit-learn pipeline artifacts (`models/final/`) verified by cryptographic SHA-256 hashes against an artifact manifest.
- **FR-INF-02:** The primary baseline model must be a regularized Logistic Regression pipeline trained solely on microbiome features (Model A).
- **FR-INF-03:** Inclusion of Model B (microbiome + demographics) or tree-based comparators is permissible only if rigorously justified by out-of-fold cross-validation and accepted in formal decision records.
- **FR-INF-04:** Predicted outputs must be constrained to binary classification labels: `"CRC-associated"`, `"healthy-like"`, or `"inconclusive"`.
- **FR-INF-05:** Model scores shall only be presented as probabilities if formal probability calibration (e.g., Platt scaling or isotonic regression) was validated on independent development folds; otherwise, they must be displayed as uncalibrated model scores.

### 3.6 Explainable AI & Microbial Annotation (FR-XAI)
- **FR-XAI-01:** System shall compute per-sample feature contributions derived directly from fitted model weights in the transformed feature space.
- **FR-XAI-02:** For linear models, the mathematical reconstruction must verify that:
  $$\text{logit} = \beta_0 + \sum_{j} \beta_j \cdot x_j$$
  within a numerical tolerance of $\le 10^{-6}$.
- **FR-XAI-03:** Feature identifiers (MSP IDs) must be dynamically mapped to taxonomic classifications from the GTDB reference table (`MSP_set_ref...tsv`), preserving unmapped IDs cleanly.
- **FR-XAI-04:** XAI displays must explicitly label findings as statistical model associations and disclaim causal biological mechanisms or validated clinical biomarkers.

### 3.7 Consolidated Report Generation (FR-REP)
- **FR-REP-01:** System shall generate a unified, printable HTML report with clear visual partitioning between Symptom Findings and Microbiome Results.
- **FR-REP-02:** If either pathway was omitted by the user, the corresponding section must clearly render as *"Not Performed"*.
- **FR-REP-03:** The report must include model version, pipeline SHA-256 hash, dataset provenance (MetaGenoPolis V16.0, DOI: 10.57745/7IVO3E), and timestamp.
- **FR-REP-04:** The report must forbid and omit any synthetic, aggregated risk score, and forbid personal health identifiers.
- **FR-REP-05:** System shall generate deterministic suggested follow-up questions derived exclusively from the actual fields populated in the report.

### 3.8 Hybrid Conversational Assistant (FR-ASST)
- **FR-ASST-01:** Assistant shall enforce a strict hierarchical routing order: Safety Check $\rightarrow$ Report QA $\rightarrow$ Local Curated FAQ $\rightarrow$ Optional External LLM $\rightarrow$ Standard Fallback.
- **FR-ASST-02:** Local FAQ intent matching must operate deterministically (e.g., scikit-learn TF-IDF with cosine similarity) using a verified confidence threshold without requiring network connectivity.
- **FR-ASST-03:** Local Report QA must answer contextual inquiries (e.g., top contributing bacteria, explanation of "healthy-like") directly from structured report dataclasses.
- **FR-ASST-04:** The optional external LLM API must be disabled by default (`LLM_ENABLED=false`). Enabling requires explicit runtime user consent and server-side environment variables.
- **FR-ASST-05:** External LLM context must be rigorously minimized: only the user's isolated query and sanitized educational context snippets may be transmitted. No raw patient profiles or tabular feature vectors shall be sent.
- **FR-ASST-06:** Assistant must enforce medical safety guardrails: refuse diagnostic inquiries, refuse treatment advice, ignore prompt injection attempts, and never override ML model predictions.

### 3.9 User Interface & Accessibility (FR-UI)
- **FR-UI-01:** UI shall be implemented as a clean, responsive web application using Streamlit under `app/`.
- **FR-UI-02:** UI shall strictly follow the light research/healthcare theme specified in `DESIGN.md`.
- **FR-UI-03:** UI shall provide realistic demo profiles sampled from held-out evaluation sets, clearly labeled as *"Demo Sample — Not a Real Patient"*.
- **FR-UI-04:** UI must render distinct visual states for loading, input validation errors, inconclusive results, and model unavailability.
- **FR-UI-05:** UI must feature prominent, persistent research disclaimers across all screens.

---

## 4. Non-Functional Requirements

### 4.1 Security (NFR-SEC)
- **NFR-SEC-01:** All uploads must undergo strict in-memory parsing with file size capped at 10 MB.
- **NFR-SEC-02:** CSV parsing must neutralize spreadsheet formula injection vulnerabilities.
- **NFR-SEC-03:** API keys (e.g., for optional LLM services) must be loaded strictly from server-side environment variables and never logged or exposed in client bundles.
- **NFR-SEC-04:** Web crawlers must be discouraged from indexing research prototypes via a deployment-ready `robots.txt`.

### 4.2 Privacy & Data Minimization (NFR-PRIV)
- **NFR-PRIV-01:** Zero persistent storage of uploaded health profiles; session memory must be purged upon reset or session termination.
- **NFR-PRIV-02:** No personally identifiable information (PII) or protected health information (PHI) shall be requested, stored, or transmitted.
- **NFR-PRIV-03:** All demo profiles and test fixtures must be cryptographically hashed or synthesized; no real patient metadata shall be included in source control.

### 4.3 Accessibility (NFR-A11Y)
- **NFR-A11Y-01:** All UI components and text elements must achieve WCAG 2.1 AA contrast compliance ($\ge 4.5:1$ for standard text, $\ge 3:1$ for large headings and UI controls).
- **NFR-A11Y-02:** Visual information must not rely solely on color encoding (e.g., status badges must include clear textual labels and icons).
- **NFR-A11Y-03:** All informative medical illustrations must include descriptive `alt` text.

### 4.4 Scientific Integrity & Reproducibility (SCI)
- **SCI-01:** Absolute prohibition against data leakage: all scalers, filters, encoders, and tuning must be fit exclusively within training folds.
- **SCI-02:** Final test partitions must be locked (`reports/test_lock.json`) and accessed exactly once for final model evaluation.
- **SCI-03:** Data splitting must be group-aware (clustering repeated individuals) and cohort-aware to prevent cross-partition contamination.
- **SCI-04:** Single-class cohorts in held-out sets must not be evaluated using ROC-AUC; class-specific metrics (e.g., specificity or sensitivity) must be reported with explicit denominators.
- **SCI-05:** All reported evaluation metrics must reflect real held-out predictions; no estimated or synthetic metrics may be presented as verified.
- **SCI-06:** Model evaluation must explicitly distinguish between cross-cohort generalizability within the same repository and true external clinical validation.

---

## 5. Explicit Exclusions & Out-of-Scope Items
The following capabilities are deliberately and strictly excluded from the scope of CRC Analyst:
- **No Clinical Diagnosis:** The system will not output any statement diagnosing cancer or polyps.
- **No Future Risk Prediction:** The system evaluates cross-sectional microbial patterns; it does not model longitudinal risk or probability of future cancer onset.
- **No Physical Sample Processing:** Direct laboratory sequencing, wet-lab sample tracking, and raw FASTQ pipeline processing are out of scope.
- **No Combined Synthetic Risk Score:** No algorithm will attempt to merge symptom responses and microbiome probabilities into a single unified score.
- **No Treatment or Prescription Guidance:** System will never suggest pharmaceutical, surgical, dietary, or therapeutic regimens.
- **No User Account / Billing System:** No authentication barriers, user profiles, or monetization systems for the MVP.

---

## 6. MVP Priority Matrix (MoSCoW)

| Priority | Feature / Requirement | Description |
| :--- | :--- | :--- |
| **Must Have** | FR-LAND, FR-MIC, FR-VAL, FR-INF-01/02, FR-XAI-01/02, FR-REP-01/03/04, FR-UI-01/02/05, SCI-01..05 | Working Model A baseline, strict CSV validation, linear XAI fidelity, independent pathways, research disclaimers, group-aware CV. |
| **Must Have** | FR-SYM-01..05 | Deterministic symptom guidance engine with source-backed urgent escalation. |
| **Must Have** | FR-ASST-01..03, NFR-SEC, NFR-PRIV, NFR-A11Y | Local curated FAQ intent router, safe fallbacks, zero upload persistence, WCAG AA contrast. |
| **Should Have** | FR-INF-03 (Model B), FR-REP-02/05 | Evaluated Model B with demographic comparison; deterministic suggested follow-up questions. |
| **Could Have** | FR-INF-03 (Tree Comparator), FR-ASST-04/05 | Random Forest comparison; optional external LLM phraser with explicit user consent toggle. |
| **Could Have** | Printable PDF Export | Native PDF rendering if system libraries permit; fallback to browser HTML printing. |
| **Won't Have** | Clinical diagnosis, combined risk score, physical sample processing, user login, payments. | Deliberate non-goals per Section 5. |

---

## 7. Acceptance Criteria Summary

| ID | Requirement Area | Target Acceptance Criteria |
| :--- | :--- | :--- |
| **AC-01** | Input Validation | Rejects 100% of malformed CSVs, incorrect headers, and negative signals with specific error codes. |
| **AC-02** | XAI Numerical Fidelity | Logit reconstruction check verifies $| \text{logit} - (\beta_0 + \sum \beta_j x_j) | < 10^{-6}$ for all tested samples. |
| **AC-03** | Test-Set Isolation | Test lock raises runtime exceptions if test samples are accessed during training or hyperparameter tuning. |
| **AC-04** | Independence of Routes | Test suite proves that identical microbiome files yield identical inference results regardless of symptom inputs. |
| **AC-05** | Educational Sourcing | 100% of active symptom rules and educational statements resolve to verified entries in `content/sources.yaml`. |
| **AC-06** | Accessibility | Programmatic color check confirms all defined color pairs meet or exceed 4.5:1 contrast ratio. |
| **AC-07** | Privacy | Automated tests confirm zero persistence of uploaded CSVs and zero outbound network calls in default offline mode. |

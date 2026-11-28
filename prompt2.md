# MASTER IMPLEMENTATION PROMPT — CRC Microbiome Analyst (Frontend & Clinical Backend Track)

**Target Agent:** Autonomous Coding Agent / AI Assistant  
**Track:** Clinical Backend Services, Clinical Rules Engine, Agent Orchestration, Report Generator, Hybrid Assistant & Accessible Streamlit UI (Prompts 08–13)  
**Workspace:** `c:\Users\adhya\Documents\CRC-Microbiome-Analyst`  
**Binding Rules:** Read `AGENTS.md`, `PRD.md`, `DESIGN.md`, `ARCHITECTURE.md`, `RULES.md`, and `DECISIONS.md` before executing any phase.

---

## 1. Architectural Mission & Scope

You are assigned to build the entire production-grade frontend and clinical support backend for the **CRC Microbiome Analyst** platform in parallel with ongoing model evaluations.

### Key Deliverables:
1. **Prompt 08:** Production input parser, schema validator, model loader, and prediction service (`src/crc_analyst/inference/`).
2. **Prompt 09:** Authoritative medical educational content and independent deterministic symptom guidance module (`content/` and `src/crc_analyst/symptoms/`).
3. **Prompt 10:** Deterministic assessment agent state machine and tool orchestrator (`src/crc_analyst/agent/`).
4. **Prompt 11:** Structured clinical report generator (HTML/Markdown export) and deterministic contextual question engine (`src/crc_analyst/report/`).
5. **Prompt 12:** Hybrid clinical assistant (local FAQ + report Q&A + optional privacy-guarded LLM router, `src/crc_analyst/assistant/`).
6. **Prompt 13:** Accessible, multi-page Streamlit healthcare web application complying with WCAG 2.1 AA standards (`app/`).

---

## 2. Inviolable Governance & Clinical Safeguards

> [!CAUTION]
> 1. **Research Prototype Boundary:** Every UI page, report, and assistant answer MUST prominently display:  
>    *"Research prototype only. Not approved for diagnostic use. A healthy-like result never rules out colorectal cancer. Always consult a qualified physician."*  
> 2. **Never Fabricate Medical Claims:** All symptom and screening rules must trace to real authoritative sources (NCI, CDC, USPSTF, WHO, NHS) in `content/sources.yaml`. Unverified rules must remain `status: PENDING_VERIFICATION` and inactive.  
> 3. **Architectural Independence:** The symptom guidance module must NEVER import or receive inputs from the microbiome ML model, and the ML model must NEVER receive symptom data. They remain two distinct, parallel clinical signals.  
> 4. **No Test Set Contamination:** Do not modify `reports/test_lock.json` or touch test partition data. Use only `models/final/` or `models/dev/` artifacts and test fixtures.  
> 5. **Design System Adherence:** Strictly apply the color tokens and typography from `DESIGN.md` (Deep Teal `#0F4C5C`, Coral Accent `#E36414`, Slate `#0F172A`, Light Cream `#F8FAFC`). All interactive elements must satisfy 4.5:1 contrast for normal text.

---

## 3. Detailed Phase Specifications

```mermaid
flowchart TD
    P08["Prompt 08: Inference Engine<br/>Input Parser & Validator"] --> P10["Prompt 10: Deterministic Agent<br/>Clinical State Machine"]
    P09["Prompt 09: Symptom Rules<br/>& Educational Content"] --> P10
    P10 --> P11["Prompt 11: Clinical Report<br/>& Suggested Questions"]
    P09 & P11 --> P12["Prompt 12: Hybrid Assistant<br/>Local FAQ & Intent Router"]
    P08 & P10 & P11 & P12 --> P13["Prompt 13: Streamlit UI<br/>Accessible Multi-Page App"]
```

---

### Phase 1: Prompt 08 — Input Parser, Schema Validator & Prediction Service

#### Location: `src/crc_analyst/inference/` & `docs/INPUT_CONTRACT.md`

1. **Input Contract (`docs/INPUT_CONTRACT.md`):**
   - Document required CSV format: single row per sample, 2,543 MSP abundance columns (`msp_0001` through `msp_2957`), optional `sample_id`.
   - Abundance semantics: relative abundance normalized [0, 100]. Document handling of zeros (biological absence) vs missing cells (reject).
   - Provide `scripts/make_input_template.py` to generate sample CSV templates.

2. **Parser & Validator (`src/crc_analyst/inference/validator.py`):**
   - Safe CSV loading with strict size limits (max 5 MB) and encoding validation (UTF-8).
   - Check headers: reject duplicate columns, verify all 2,543 required MSP features are present.
   - Column reordering: deterministically sort columns to match `models/final/feature_schema.json`.
   - Value checks: reject NaNs, infs, negative values, and CSV formula injection characters (`=`, `+`, `-`, `@`).
   - Plausibility heuristics: warn if row sum is outside [70.0, 110.0] for relative abundance.
   - Typed output:
     ```python
     @dataclass
     class ValidationResult:
         ok: bool
         error_codes: list[str]  # e.g., E_FILE_TYPE, E_MISSING_FEATURES, E_NONNUMERIC
         messages: list[str]
         warnings: list[str]
         cleaned_df: Optional[pd.DataFrame] = None
     ```

3. **Prediction Service (`src/crc_analyst/inference/service.py`):**
   - Verifies SHA-256 of `final_model_pipeline.joblib` before loading.
   - Executes calibrated pipeline: computes probability $P(CRC)$, applies locked decision threshold (`0.475`), and flags abstention band (`[0.425, 0.525]`).
   - Output schema:
     ```python
     @dataclass
     class InferenceResult:
         status: str  # "CRC-associated" | "healthy-like" | "inconclusive"
         calibrated_probability: float
         threshold: float
         abstained: bool
         model_hash: str
         feature_schema_hash: str
         timestamp_utc: str
     ```

4. **Tests (`tests/test_inference.py`):**
   - Test invalid fixtures (missing columns, NaN values, negative values, oversized file) and assert model is NEVER called.
   - Test valid profile and assert deterministic probability output.

---

### Phase 2: Prompt 09 — Medical Educational Content & Independent Symptom Guidance

#### Location: `content/` & `src/crc_analyst/symptoms/`

1. **Authoritative Sourcing (`content/sources.yaml`):**
   - Register real guidelines: NCI (Colorectal Cancer Screening), CDC, USPSTF (Screening for Colorectal Cancer, Recommendation Statement), NHS.
   - Schema per source: `id`, `title`, `publisher`, `url`, `access_date`, `status: VERIFIED_BY_AGENT`.

2. **Educational Markdown Content (`content/education/`):**
   - `01_what_is_crc.md`: Anatomy, polyps, adenoma-to-carcinoma sequence, education on stages 0–IV (never assign patient stage).
   - `02_symptoms_and_risks.md`: Non-specific bowel symptoms, unexplained weight loss, hematochezia, family history.
   - `03_screening_overview.md`: Colonoscopy, FIT/FOBT, stool DNA, screening age guidelines (USPSTF 45–75).
   - `04_microbiome_science.md`: Gut dysbiosis, driver vs passenger bacteria (*Fusobacterium nucleatum*, *Bacteroides fragilis*), research prototype scope.

3. **Symptom Guidance Engine (`src/crc_analyst/symptoms/engine.py`):**
   - Input: Age band, symptom checkboxes (rectal bleeding, change in bowel habits > 4 weeks, abdominal pain, unexplained weight loss, iron deficiency anemia), family history.
   - Rules configured in `content/symptom_rules.yaml`.
   - Escalation levels:
     - `URGENT_CARE`: e.g. severe acute bleeding, peritoneal signs.
     - `PROMPT_MEDICAL_REVIEW`: persistent rectal bleeding or bowel changes > 4 weeks in age >= 45.
     - `DISCUSS_WITH_CLINICIAN`: mild or intermittent symptoms, routine screening age.
     - `GENERAL_INFORMATION`: asymptomatic.
   - Rule Output: `SymptomGuidance` containing guidance level, actionable advice, source IDs, and mandatory sentence: *"The absence of symptoms does not rule out colorectal polyps or cancer."*

4. **Tests (`tests/test_symptoms.py`):**
   - Verify zero import of `src.crc_analyst.models` or `src.crc_analyst.inference` (isolation test).
   - Assert all active rules map to valid sources in `sources.yaml`.
   - Assert asymptomatic evaluations include the non-exclusion disclaimer.

---

### Phase 3: Prompt 10 — Deterministic Assessment Agent & State Machine

#### Location: `src/crc_analyst/agent/`

1. **State Machine (`src/crc_analyst/agent/states.py`):**
   - States:
     - `IDLE`: Initial landing state.
     - `AWAITING_INPUT`: Collecting stool microbiome CSV and/or optional symptom intake.
     - `VALIDATING`: Running input parser and schema validator.
     - `RUNNING_INFERENCE`: Executing ML model on valid microbiome profile.
     - `EVALUATING_SYMPTOMS`: Running independent deterministic symptom engine.
     - `SYNTHESIZING`: Combining dual signals into structured assessment.
     - `REPORT_READY`: Final state delivering clinical summary.
     - `ERROR`: Handling parsing, validation, or system exceptions.

2. **Orchestrator (`src/crc_analyst/agent/orchestrator.py`):**
   - Manages state transitions deterministically without external API latency.
   - Maintains an immutable audit trail of state transitions with UTC timestamps.
   - Ensures decoupling: user can run (a) microbiome only, (b) symptoms only, or (c) both together.
   - Synthesis logic:
     - Microbiome `CRC-associated` + Urgent Symptoms -> `HIGH_PRIORITY_CLINICAL_FOLLOWUP`.
     - Microbiome `inconclusive` (abstained) -> Disclose uncertainty, explain score fell in `[0.425, 0.525]`.
     - Microbiome `healthy-like` + Symptoms -> Explicitly state: *"Microbial profile shows lower association with CRC patterns, but reported symptoms warrant independent clinical evaluation."*

3. **Tests (`tests/test_agent.py`):**
   - Test full state transition paths (microbiome-only, symptom-only, dual intake, error handling).
   - Assert audit trail records every transition.

---

### Phase 4: Prompt 11 — Structured Report Generator & Contextual Questions

#### Location: `src/crc_analyst/report/`

1. **Report Generator (`src/crc_analyst/report/generator.py`):**
   - Generates structured `ClinicalReport` dataclass:
     - Patient / Sample ID (de-identified or optional intake).
     - Execution timestamp and system version.
     - Microbiome Findings: Calibrated probability, decision threshold (0.475), status, confidence band, top associated taxa.
     - Symptom Guidance: Triggered rules, recommended clinical action, source citations.
     - Disclaimers and clinical recommendations.
   - Export formats:
     - Formatted Markdown (`generate_markdown()`).
     - Standalone printable HTML (`generate_printable_html()`) styled with clean medical print typography (`@media print` rules).

2. **Contextual Suggested Questions (`src/crc_analyst/report/questions.py`):**
   - Reads `content/question_templates.yaml`.
   - Condition-based question generation (max 5 questions):
     - If `CRC-associated`: "What does a CRC-associated microbial pattern mean?", "Which specific bacteria contributed most to this score?"
     - If `inconclusive`: "Why was my test result inconclusive?", "What is an abstention band?"
     - If `healthy-like` + symptoms: "Why do I still need a colonoscopy if my microbiome score is low?"
     - If age >= 45: "What are the recommended screening guidelines for someone my age?"
   - All questions must map to registered answer handlers in Prompt 12.

3. **Tests (`tests/test_report.py`):**
   - Assert markdown and HTML outputs contain mandatory disclaimers.
   - Assert suggested questions never exceed 5 and evaluate conditions accurately.

---

### Phase 5: Prompt 12 — Hybrid Assistant Router & Safety Guardrails

#### Location: `src/crc_analyst/assistant/`

1. **Offline FAQ Knowledge Base (`content/faq.yaml`):**
   - Curated Q&A on CRC screening, microbiome science, interpretation of scores, colonoscopy prep, false positives/negatives.
   - Exact text matching and keyword/semantic intent matching without needing an external API.

2. **Report Q&A Handler (`src/crc_analyst/assistant/report_qa.py`):**
   - Answers contextual user questions using fields directly from `ClinicalReport`.
   - Supported intents: `MEANING_OF_RESULT`, `TOP_FEATURES`, `ABSTENTION_EXPLANATION`, `SYMPTOM_NEXT_STEPS`, `SCREENING_INTERVALS`.

3. **Safety Guardrail Router (`src/crc_analyst/assistant/router.py`):**
   - Input red-line scanner:
     - Strips potential PII (names, SSNs, phone numbers, exact birth dates).
     - Detects acute medical emergencies (e.g., "I'm bleeding heavily and passing out") -> immediately triggers emergency notice: *"Please call emergency services (911/999) or visit an emergency room immediately."*
   - If user asks clinical advice outside scope: deflects safely to physician consultation.
   - Fallback: local FAQ is always available offline even when no LLM API key (`GEMINI_API_KEY`) is set.

4. **Tests (`tests/test_assistant.py`):**
   - Test emergency intent routing.
   - Test offline FAQ lookup.
   - Test report Q&A slot extraction.

---

### Phase 6: Prompt 13 — Accessible Streamlit Web Application

#### Location: `app/`

1. **App Architecture:**
   - Multi-page Streamlit application:
     - `app/Home.py`: Platform overview, clinical disclaimers, rapid triage navigation.
     - `app/pages/1_Analysis.py`: Dual-mode intake (file uploader for stool profile CSV + interactive symptom questionnaire), assessment agent execution, results display with gauge meters and abstention indicators.
     - `app/pages/2_Report.py`: Interactive clinical summary, expandable sections, HTML download button.
     - `app/pages/3_Assistant.py`: Interactive hybrid chat assistant with one-click contextual suggested questions.
     - `app/pages/4_Education.py`: Sourced patient education articles, screening guidelines, and microbiome science explainers.
     - `app/pages/5_Model_Evidence.py`: Transparent model cards, Kaggle verification hashes, ROC/PR curves, and calibration plots.

2. **Design Tokens & Accessibility (WCAG 2.1 AA):**
   - Custom CSS injected via `app/utils/styling.py`:
     - Deep Teal (`#0F4C5C`) headers and primary buttons.
     - Coral Accent (`#E36414`) for alert callouts and key highlights.
     - Dark Slate (`#0F172A`) body text on off-white (`#F8FAFC`) background (contrast ratio > 7:1).
     - Focus indicators, high-contrast borders, accessible font sizes (>= 16px body).
   - Demo Profiles: Provide dropdown selector with 3 pre-loaded de-identified sample profiles (1 CRC, 1 Control, 1 Inconclusive/Borderline) for one-click reviewer evaluation.

3. **Validation & Testing:**
   - Create `scripts/check_contrast.py` verifying color palette contrast compliance.
   - Automated app import smoke tests (`tests/test_app_smoke.py`).

---

## 4. Verification & Handoff Standard

When completing any module in this track:
1. Run local test suite: `.venv\Scripts\pytest.exe -v tests/`
2. Maintain clean Git commits per completed prompt.
3. Provide summary report of tests passed, created files, and verified schemas.

# System Architecture and Technical Specifications — ARCHITECTURE.md

**Document ID:** ARCH-001  
**Project:** CRC Analyst  
**Architecture Style:** Modular Clean Architecture (Decoupled Core, Deterministic Agent, Streamlit Presentation)  
**Status:** PROPOSED / APPROVED FOR IMPLEMENTATION  
**Last Updated:** 2026-11-28  

---

## 1. High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph UI ["Presentation Layer (Streamlit Web App)"]
        Landing["Landing & Education (Home.py)"]
        RouteSelect["Assessment Route Selection (1_Assessment.py)"]
        SymptomUI["Symptom Questionnaire (2_Symptoms.py)"]
        MicrobiomeUI["Microbiome Upload & Results (3_Microbiome.py)"]
        ReportUI["Consolidated Report View (4_Report.py)"]
        AssistantUI["Hybrid Assistant Panel (5_Assistant.py)"]
        EvidenceUI["Model Evidence Dashboard (6_Model_Evidence.py)"]
    end

    subgraph Agent ["Workflow & Orchestration Layer (src/crc_analyst/agent)"]
        StateMachine["Deterministic State Machine (states.py)"]
        SessionMgr["In-Memory Session Manager (session.py)"]
        ToolRegistry["Typed Tool Registry (tools.py)"]
    end

    subgraph SymptomEngine ["Independent Symptom Guidance (src/crc_analyst/symptoms)"]
        RuleEngine["Deterministic Rule Engine"]
        SymptomRules[("content/symptom_rules.yaml")]
        SourcesRegistry[("content/sources.yaml")]
    end

    subgraph InferenceEngine ["Microbiome Inference & Validation (src/crc_analyst/inference)"]
        CSVParser["Safe CSV Parser & Sanitizer"]
        SchemaValidator["MSP Schema & Scale Validator"]
        ModelLoader["Hash-Verified Model Pipeline Loader"]
        FrozenPipeline[("models/final/pipeline.joblib")]
        FeatureSchema[("models/final/feature_schema.json")]
    end

    subgraph XAIEngine ["Explainable AI Module (src/crc_analyst/xai)"]
        ContribCalc["Transformed Logit Contribution Engine"]
        FidelityCheck["Numerical Reconstruction Verifier"]
        TaxonomyMap["GTDB Taxonomy Resolver"]
        AnnotationTable[("data/processed/feature_annotations.csv")]
    end

    subgraph AssistantEngine ["Hybrid Assistant Router (src/crc_analyst/assistant)"]
        SafetyRouter["Urgency / Safety Guardrail"]
        ReportQA["Local Structured Report QA"]
        LocalFAQ["TF-IDF Intent Matcher"]
        FAQKnowledge[("content/faq.yaml")]
        OptionalLLM["Optional External LLM Client (Consent-Gated)"]
    end

    subgraph ReportEngine ["Report Generation (src/crc_analyst/report)"]
        ReportBuilder["Consolidated Report Builder"]
        QuestionGen["Deterministic Question Generator"]
        HTMLRenderer["Printable HTML Exporter"]
    end

    %% Interactions
    UI --> StateMachine
    StateMachine --> SessionMgr
    StateMachine --> ToolRegistry

    ToolRegistry --> RuleEngine
    RuleEngine --> SymptomRules
    SymptomRules --> SourcesRegistry

    ToolRegistry --> CSVParser
    CSVParser --> SchemaValidator
    SchemaValidator --> FeatureSchema
    SchemaValidator --> ModelLoader
    ModelLoader --> FrozenPipeline

    ToolRegistry --> ContribCalc
    ContribCalc --> FidelityCheck
    ContribCalc --> TaxonomyMap
    TaxonomyMap --> AnnotationTable

    ToolRegistry --> ReportBuilder
    ReportBuilder --> QuestionGen
    ReportBuilder --> HTMLRenderer

    AssistantUI --> SafetyRouter
    SafetyRouter --> ReportQA
    SafetyRouter --> LocalFAQ
    LocalFAQ --> FAQKnowledge
    SafetyRouter --> OptionalLLM

    subgraph OfflineTraining ["Offline Training & Cloud Subsystem (Kaggle / Local)"]
        SplitManifest[("reports/splits/split_manifest.csv")]
        KaggleStager["Kaggle Data Stager (scripts/kaggle_prepare_dataset.py)"]
        TestStripper["Zero-Test Enforcer (Drops 'test' partition)"]
        PrivateDataset[("Kaggle Private Dataset: crc-microbiome-training-data")]
        KaggleKernel["Kaggle Kernel (kaggle/training_pipeline.ipynb)"]
        CPUCompute["Kaggle 4-Core CPU (Scikit-Learn Models A & B)"]
        GPUCompute["Optional Nvidia T4/P100 (XGBoost Comparator)"]
        ArtifactDownloader["Kaggle Monitor & Downloader (scripts/kaggle_monitor.py)"]
        HashVerifier["SHA-256 Verifier (scripts/verify_artifacts.py)"]
    end

    SplitManifest --> TestStripper
    TestStripper --> KaggleStager
    KaggleStager --> PrivateDataset
    PrivateDataset --> KaggleKernel
    KaggleKernel --> CPUCompute
    KaggleKernel --> GPUCompute
    CPUCompute --> ArtifactDownloader
    GPUCompute --> ArtifactDownloader
    ArtifactDownloader --> HashVerifier
    HashVerifier --> FrozenPipeline
    HashVerifier --> FeatureSchema
```

---

## 2. Module Boundaries & Package Layout

The application is structured under the `crc_analyst` root package, adhering to strict separation of concerns:

```text
CRC-Microbiome-Analyst/
  app/                          # Streamlit Presentation Layer
    Home.py                     # Landing page & education
    pages/                      # Multi-page application structure
      1_Assessment.py           # Route selection
      2_Symptoms.py             # Symptom intake & guidance
      3_Microbiome.py           # Microbiome upload & ML results
      4_Report.py               # Consolidated printable report
      5_Assistant.py            # Conversational assistant
      6_Model_Evidence.py       # Model performance & telemetry
      7_About_Limitations.py    # Methodology & ethics
    static/                     # Print CSS, theme assets
  src/
    crc_analyst/
      __init__.py
      config.py                 # Configuration loader (configs/paths.yaml)
      data/                     # Raw data loading, transposing, manifests
      splits/                   # Participant/cohort-aware partitioning, test lock
      models/                   # Model training, CV, calibration, serialization
      xai/                      # Feature contributions, GTDB mapping, fidelity
      inference/                # Input parsing, validation, pipeline execution
      symptoms/                 # Rule engine, urgency escalation, guidance
      content/                  # Content loaders for educational assets
      report/                   # Report schema, HTML renderers, question templates
      assistant/                # Safety router, report QA, TF-IDF FAQ, optional LLM
  configs/                      # Configuration YAMLs (paths, eval, locks)
  content/                      # Authoritative sources, rules, FAQs, education
  data/
    raw/                        # Immutable raw inputs (gitignored)
    processed/                  # Audited matrices, metadata, annotations
    demo/                       # De-identified held-out demo samples
  kaggle/                       # Kaggle Cloud Training Subsystem (Prompt 03A)
    dataset-metadata.json       # Private dataset specification
    kernel-metadata.json        # Training kernel specification
    requirements.txt            # Pinned runtime dependencies for cloud
    training_pipeline.ipynb     # Standalone reproducible training kernel
    README.md                   # Kaggle execution manual
  models/
    dev/                        # Development models & CV metrics
    final/                      # Frozen, hash-locked deployed pipeline
  reports/                      # Audit reports, evaluation metrics, figures, handoffs
  scripts/                      # CLI automation (Kaggle push/monitor/verify, env check)
  tests/                        # Comprehensive automated test suite
```

### Strict Architectural Boundaries:
1. **Symptom Module Independence:** `crc_analyst.symptoms` must NEVER import `crc_analyst.models` or `crc_analyst.inference`. Symmetrical isolation: `crc_analyst.models` must NEVER accept symptom inputs.
2. **Offline vs. Online Separation:** Model training (`crc_analyst.models.train_*` or `kaggle/training_pipeline.ipynb`) is strictly an offline batch process. Runtime inference (`crc_analyst.inference`) loads only immutable, serialized artifacts and cannot trigger retraining.
3. **UI Purity:** Presentation pages in `app/` must never contain predictive algorithms or hardcoded metrics; all data must be retrieved from `crc_analyst` modules or precomputed evidence JSONs.
4. **Dual Artifact Export (Joblib + Pure JSON):** Training pipelines export both standard Scikit-learn `.joblib` objects AND pure-JSON model weights and feature schemas (`model_a_weights.json`, `feature_schema.json`). This ensures that runtime inference on Windows 11 host remains fully operable in pure Python without requiring native binary C-extensions (`D-013`, `D-015`).
5. **Zero-Test Cloud Leakage:** The Kaggle staging tool (`scripts/kaggle_prepare_dataset.py`) verifies and purges all final test partition rows before cloud staging. Only development training and validation folds are uploaded.

---

## 2.1 Remote Execution Architecture: Kaggle Cloud Integration

To address host-level binary C-extension restrictions on Windows 11 (`D-013`), Kaggle Cloud serves as an optional, fully automated remote training environment (`D-015`):
- **Compute Tier:** Free 4-core CPU, 30 GB RAM (unlimited runtime quota) for Scikit-learn Logistic Regression (Model A and Model B); optional Nvidia T4/P100 GPU (30 hours/week) for gradient-boosted tree comparators (XGBoost).
- **Execution Protocol:**
  1. `scripts/kaggle_prepare_dataset.py`: Extracts development folds, excludes locked test samples, bundles metadata and Parquet matrix, and verifies private visibility.
  2. `scripts/kaggle_push.py`: Pushes staged dataset and standalone kernel to Kaggle.
  3. `scripts/kaggle_monitor.py`: Polls execution status, streams execution logs, and downloads output bundles upon completion.
  4. `scripts/verify_artifacts.py`: Computes SHA-256 hashes of downloaded artifacts and validates against `training_manifest.json` before moving into `models/`.

---

## 3. Data Contracts and Schemas

### 3.1 Input CSV Contract (`docs/INPUT_CONTRACT.md`)
- **Structure:** Exactly 1 row of numeric values (representing a single patient profile) plus 1 header row.
- **Headers:** Exact case-sensitive MSP identifiers conforming to `models/final/feature_schema.json` (2,543 features in MetaGenoPolis V16.0). Optional single column `sample_id` (string).
- **Values:** Non-negative 64-bit floating point numbers.
- **Constraints:** No infinite values, no NaNs. Empty cells are treated as missing values and rejected.
- **Demographics:** If Model B is active, optional columns `age` (integer, 18–120), `gender` (`M`/`F` or `0`/`1`), `bmi` (float, 10.0–60.0) may be provided.

### 3.2 Validation Result Schema (`src/crc_analyst/inference/schema.py`)
```python
from dataclasses import dataclass
from typing import List, Optional

@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    error_codes: List[str]
    messages: List[str]
    warnings: List[str]
    sample_id: Optional[str]
    feature_count: int
    schema_version: str
```

### 3.3 Inference Result Schema (`src/crc_analyst/inference/schema.py`)
```python
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class InferenceResult:
    status: str                         # "SUCCESS", "INCONCLUSIVE", "FAILED"
    predicted_label: str                # "CRC-associated", "healthy-like", "inconclusive"
    model_score: float                  # Floating point model score
    score_type: str                     # "UNCALIBRATED_SCORE" or "CALIBRATED_PROBABILITY"
    decision_threshold: float           # Threshold from locked config
    is_abstained: bool                  # True if score falls in abstention band
    model_version: str                  # Semantic version of pipeline
    model_sha256: str                   # Cryptographic hash of loaded pipeline
    feature_schema_hash: str            # Cryptographic hash of feature schema
    execution_timestamp: str            # ISO-8601 UTC timestamp
```

### 3.4 Feature Explanation Schema (`src/crc_analyst/xai/schema.py`)
```python
from dataclasses import dataclass
from typing import List, Optional

@dataclass(frozen=True)
class FeatureContribution:
    msp_id: str
    taxon_name: str                     # Resolved GTDB species name
    raw_abundance: float
    transformed_value: float
    model_coefficient: float
    contribution_score: float           # coefficient * transformed_value
    direction: str                      # "CRC-associated" or "Healthy-associated"

@dataclass(frozen=True)
class ExplanationResult:
    sample_id: Optional[str]
    model_sha256: str
    model_intercept: float
    calculated_logit: float
    top_positive_contributions: List[FeatureContribution]
    top_negative_contributions: List[FeatureContribution]
    reconstruction_residual: float      # |logit - (intercept + sum(contrib))|
    fidelity_verified: bool             # True if residual <= 1e-6
    method_name: str                    # "Transformed Linear Decomposition"
```

### 3.5 Symptom Guidance Schema (`src/crc_analyst/symptoms/schema.py`)
```python
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class GuidanceItem:
    rule_id: str
    guidance_level: str                 # "URGENT_CARE", "PROMPT_REVIEW", "ROUTINE_DISCUSSION"
    headline: str
    recommended_action: str
    source_ids: List[str]

@dataclass(frozen=True)
class SymptomAssessmentResult:
    assessment_id: str
    has_urgent_escalation: bool
    guidance_items: List[GuidanceItem]
    collected_symptoms: List[str]
    disclaimer: str
    evaluation_timestamp: str
```

### 3.6 Consolidated Report Schema (`src/crc_analyst/report/schema.py`)
```python
from dataclasses import dataclass
from typing import Optional, List

@dataclass(frozen=True)
class ConsolidatedReport:
    report_id: str
    generated_at: str
    app_version: str
    symptom_assessment: Optional[SymptomAssessmentResult]  # None if not performed
    microbiome_inference: Optional[InferenceResult]        # None if not performed
    microbiome_explanation: Optional[ExplanationResult]    # None if not performed
    dataset_provenance: str
    suggested_questions: List[str]
    screening_disclaimer: str
```

---

## 4. State Machines for User Journeys

Both workflows operate under a unified deterministic state controller:

```mermaid
stateDiagram-v2
    [*] --> HOME
    HOME --> ROUTE_SELECT : Start Assessment

    %% Route 1: Symptoms
    ROUTE_SELECT --> SYMPTOM_INTRO : Select Symptom Route
    SYMPTOM_INTRO --> SYMPTOM_QUESTIONS : Begin Intake
    SYMPTOM_QUESTIONS --> SYMPTOM_GUIDANCE : Submit Answers
    SYMPTOM_GUIDANCE --> ROUTE_SELECT : Evaluate Microbiome Too
    SYMPTOM_GUIDANCE --> REPORT : Generate Report

    %% Route 2: Microbiome
    ROUTE_SELECT --> INTRO_CONSENT : Select Microbiome Route
    INTRO_CONSENT --> PROFILE_REQUESTED : Accept Research Terms
    PROFILE_REQUESTED --> FILE_VALIDATION : Upload CSV
    FILE_VALIDATION --> INVALID_FILE : Validation Failed
    INVALID_FILE --> PROFILE_REQUESTED : Re-upload File
    FILE_VALIDATION --> DEMOGRAPHIC_QUESTIONS : Valid (Model B Active)
    FILE_VALIDATION --> INPUT_READY : Valid (Model A Baseline)
    DEMOGRAPHIC_QUESTIONS --> INPUT_READY : Submit Demographics
    INPUT_READY --> MODEL_INFERENCE : Execute Pipeline
    MODEL_INFERENCE --> MODEL_UNAVAILABLE : Hash/Artifact Error
    MODEL_INFERENCE --> EXPLANATION : Success
    EXPLANATION --> REPORT : Generate Report

    %% Consolidated Terminal
    REPORT --> [*]
```

### State Guardrails:
- `INVALID_FILE`, `MODEL_UNAVAILABLE`, `MISSING_REQUIRED_INPUT`, and `INCONCLUSIVE` are terminal or error-handling states; they are strictly prohibited from generating predictions or populating XAI explanations.
- A user may complete Route 1, Route 2, or both in any sequence. State variables for each route are stored in independent branches of the session state.

---

## 5. Assistant Routing & Guardrail Hierarchy

The conversational assistant enforces strict sequential evaluation to eliminate medical safety risks:

```mermaid
flowchart TD
    Query["User Input Message"] --> SafetyCheck{"1. Urgency / Safety Check<br/>Does query express acute/severe pain,<br/>heavy bleeding, or emergency?"}
    SafetyCheck -- Yes --> UrgentReply["Emit Urgent Medical Escalation<br/>Direct to emergency care immediately"]
    SafetyCheck -- No --> ReportCheck{"2. Report Explanations<br/>Does query map to active report<br/>(features, score, limitations)?"}
    ReportCheck -- Yes --> ReportReply["Synthesize answer directly from<br/>structured ConsolidatedReport dataclass"]
    ReportCheck -- No --> FAQCheck{"3. Local Curated FAQ<br/>TF-IDF cosine similarity >= threshold?"}
    FAQCheck -- Yes --> FAQReply["Return verified offline answer<br/>with authoritative source URLs"]
    FAQCheck -- No --> LLMConsent{"4. Optional External LLM<br/>LLM_ENABLED=true AND user consented?"}
    LLMConsent -- Yes --> LLMCall["Execute Minimized LLM API Call<br/>Vetted context only; post-check reply"]
    LLMConsent -- No --> FallbackReply["Safe Offline Fallback<br/>Provide deterministic educational guidance<br/>and suggest verified follow-up questions"]
```

---

## 6. Privacy & Security Architecture

1. **In-Memory Volatility:** Uploaded microbiome CSV matrices are read into memory streams (via Python `io.StringIO` / `pandas`), validated, scored, and discarded. No temporary files or raw upload caches are written to disk.
2. **Spreadsheet Formula Injection Defense:** String values in metadata columns are scrubbed to neutralize characters (`=`, `+`, `-`, `@`) that could trigger formula execution if exported to spreadsheet tools.
3. **Third-Party Sanitization:** In the optional LLM pathway, under no circumstances are raw feature vectors or participant IDs dispatched to an external API. The prompt is injected only with sanitized, general question strings and pre-approved educational excerpts.
4. **Environment Isolation:** Secrets (`LLM_API_KEY`) reside exclusively in `.env` (gitignored), accessed via `os.environ`.

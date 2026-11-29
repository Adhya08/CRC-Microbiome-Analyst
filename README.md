# CRC Analyst — Colorectal Cancer Microbiome Research Prototype

[![Build & Tests](https://img.shields.io/badge/Tests-93%2F93%20Passing%20(100%25)-success.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/reports/test_log.txt)
[![Kaggle Verified](https://img.shields.io/badge/Kaggle%20Execution-Linux%20Python%203.13-blue.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/reports/kaggle_runs/)
[![Model Performance](https://img.shields.io/badge/Test%20ROC--AUC-0.6935-teal.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/reports/final_metrics.json)
[![Latency](https://img.shields.io/badge/Page%20Load-~238ms-brightgreen.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/.streamlit/config.toml)
[![Accessibility](https://img.shields.io/badge/WCAG%202.1%20AA-Compliant%20(%E2%89%A54.5%3A1)-brightgreen.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/scripts/check_contrast.py)
[![License: Research Only](https://img.shields.io/badge/License-Research_Prototype-orange.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/RULES.md)

---

## 1. Project Overview

**CRC Analyst** is an open-source, AI-guided computational biology research prototype designed to investigate machine learning classification of human fecal microbiome abundance profiles into **CRC-associated** and **healthy-like** patterns, paired with an independent, source-backed **clinical symptom guidance** module.

Developed as a submission for *13th Protocol: An AI Hackathon*, CRC Analyst demonstrates end-to-end scientific rigor, exact linear explainable AI (XAI), calibrated epistemic abstention, and strict clinical safety boundaries for high-dimensional metagenomic data.

> [!CAUTION]
> **RESEARCH PROTOTYPE ONLY — NOT A CLINICAL DIAGNOSTIC TOOL**  
> CRC Analyst is strictly an experimental research and educational platform. It does **not** diagnose colorectal cancer, colorectal adenomas, or gastrointestinal disease, does not predict future cancer risk, and is **not a substitute for standard clinical screening** (such as colonoscopy or fecal immunochemical testing).  
> **A "healthy-like" classification does NOT rule out colorectal cancer.** Anyone experiencing persistent gastrointestinal symptoms, rectal bleeding, or unexplained weight loss must immediately consult a qualified physician.

---

## 2. Key Architecture and Product Features

```mermaid
flowchart TD
    subgraph UI["Streamlit Research Interface (Stitch Design System — Port 8550)"]
        Home["Home: Educational Anatomy & Scope"]
        Analysis["1. Analysis: Dual-Mode Assessment"]
        Report["2. Report: Clinical Consultation Generator"]
        Assistant["3. Assistant: Responsive Hybrid Clinical QA"]
        Education["4. Education: Sourced Guidelines"]
        Evidence["5. Model Evidence: Transparent Metrics"]
    end

    subgraph DataPathways["Isolated Evaluation Pathways"]
        CSV["Microbiome CSV Profile<br/>(2,543 MSP Markers)"] --> Model["Model A Pipeline<br/>(Prevalence + Log10 + L1 Logistic + Platt Calibration)"]
        Symp["Symptom Questionnaire<br/>(Age, Bleeding, Habits, Anemia)"] --> Rules["Symptom Rule Engine<br/>(USPSTF, NCI, CDC, NHS, WHO)"]
    end

    subgraph CoreEngine["Clinical Decision & Synthesis Layer"]
        Model --> XAI["Exact Linear XAI Engine<br/>(|Residual| &lt; 10⁻¹²; GTDB Lineages)"]
        Model & Rules --> Agent["Assessment Orchestrator & State Machine"]
        Agent --> Abstention["Epistemic Abstention Gate<br/>[0.425, 0.525]"]
    end

    Abstention --> Analysis & Report
    XAI --> Analysis & Evidence
```

### Core Capabilities:
1. **Dual Independent Pathways:** Self-reported symptoms never feed into the machine learning model; the model evaluates pure metagenomic abundance, while symptoms trigger authoritative guideline rules.
2. **Red-Flag Clinical Precedence:** A healthy-like microbiome prediction **never overrides** red-flag symptoms (e.g., persistent rectal bleeding forces an urgent care advisory regardless of microbial probability).
3. **Calibrated Epistemic Abstention:** Rather than forcing fragile binary calls on borderline metagenomes, the model abstains within the `[0.425, 0.525]` probability band, classifying uncertain samples as **Inconclusive** and significantly reducing false reassurances.
4. **Exact Linear Explainability:** Closed-form logit decomposition with zero numerical approximation error ($< 10^{-12}$), directly mapping predictive weights to Genome Taxonomy Database (GTDB) species lineages.
5. **High-Performance Architecture (< 250ms Page Loads):** In-memory shared pipeline caching (`load_cached_pipeline`), cached taxonomic records, background pre-warming on Home landing, and disabled external telemetry ensure instantaneous screen transitions.
6. **Hardened & Responsive Clinical Assistant:** Offline hybrid router combining PII scrubbing, emergency red-line detection, prompt-injection defense, stop-word filtered search, fuzzy typo tolerance (`difflib`), and 15+ comprehensive clinical FAQ entries with interactive starter pills.
7. **Privacy & Security by Design:** 100% in-memory CSV parsing with zero persistent raw data storage, formula injection sanitization, and automated prompt-injection / jailbreak deflection.
8. **Accessible Clinical Design:** Multi-page UI built using the Stitch design system tokens (`#0f1e36` Navy, `#0d9488` Teal, `#991b1b` Crimson, `#f8fafc` Slate), fully compliant with WCAG 2.1 AA accessibility standards ($\ge 4.5:1$ contrast ratio).

---

## 3. Measured Empirical Performance (Untouched Test Partition)

Following Architectural Decision Record `D-015`, model development, hyperparameter selection, and calibration were frozen in Stage A. The untouched test partition ($N=391$ held-out patient samples across 15 international cohorts) was unlocked exactly once with full audit logging in `reports/test_lock.json`.

All metrics reported below represent **real empirical measurements** with 1,000 participant-clustered bootstrap resamples:

| Metric | Point Estimate | 95% Bootstrap CI | Baseline / Reference |
| :--- | :---: | :---: | :--- |
| **ROC-AUC** | **0.6935** | [0.6353, 0.7446] | 0.5000 (Random Guess) |
| **Average Precision (PR-AUC)** | **0.6330** | [0.5742, 0.7063] | 0.4348 (Class Prevalence) |
| **Trapezoidal PR-AUC** | **0.6284** | — | — |
| **Calibrated Brier Score** | **0.2193** | [0.2076, 0.2322] | 0.2591 (Uncalibrated Baseline) |
| **Expected Calibration Error (ECE)** | **0.1584** | — | 10 equal-width bins |
| **Full Test Sensitivity** | **0.5647** | [0.4824, 0.6354] | 96 / 170 CRC detections |
| **Full Test Specificity** | **0.7738** | [0.7149, 0.8281] | 171 / 221 true controls |
| **Optimal Operating Threshold** | **0.4750** | — | Locked via Youden's J ($J = 0.4068$) |

### Calibrated Abstention Performance (Selective Classification)
- **Abstention Band:** `[0.425, 0.525]` (samples flagged as *Inconclusive / Abstain*)
- **Inconclusive Rate:** **25.06%** (98 of 391 test samples)
- **Answered Sample Accuracy:** **70.65%** (vs 68.29% un-abstained accuracy)
- **Answered Specificity:** **81.21%** (138 / 170 answered controls)
- **Answered Sensitivity:** **57.03%** (73 / 128 answered CRC cases)

---

## 4. Key Biomarker Discoveries & XAI Signatures

Sparse L1 regularization identified 569 non-zero metagenomic features out of 2,543 candidates. Per-sample logit decomposition attributes statistical signal to specific species:

- **Elevated CRC Drivers (Positive Risk Logit):**
  - *Fusobacterium nucleatum* (enriched in human colorectal adenocarcinoma tissue and stool)
  - *Peptostreptococcus stomatis* (oral-gut pathogen associated with mucosal biofilms)
  - *Parvimonas micra* (anaerobic commensal associated with microenvironmental dysbiosis)
  - *Gemella morbillorum* (opportunistic bacteremia pathogen)
- **Protective Signatures (Negative Risk Logit):**
  - *Faecalibacterium prausnitzii* (key anti-inflammatory butyrate producer, consistently depleted in CRC)
  - *Roseburia hominis* (short-chain fatty acid producer maintaining mucosal barrier integrity)
  - *Bifidobacterium adolescentis* (commensal supporting gut homeostasis)

---

## 5. Quickstart & Installation Guide

### Prerequisites
- Python 3.11, 3.12, 3.13, or 3.14
- Git

### Installation Steps

```powershell
# 1. Clone the repository
git clone https://github.com/Adhya08/CRC-Microbiome-Analyst.git
cd CRC-Microbiome-Analyst

# 2. Create and activate a Python virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 4. Verify system environment and raw data integrity
python scripts/check_env.py
```

### Running the Verification Suites

```powershell
# Run the complete test suite (93 tests across all modules)
pytest -v tests/

# Run repository security and secrets audit scanner
python scripts/security_scan.py

# Run WCAG 2.1 AA color contrast compliance check
python scripts/check_contrast.py
```

### Launching the Interactive Web Application

The application is pre-configured to run on port **8550**:

```powershell
# Launch the Streamlit application
streamlit run app/Home.py
```
Open your browser to: **[http://localhost:8550](http://localhost:8550)**.

---

## 6. Pre-Loaded Demo Profiles

To facilitate immediate testing without requiring laboratory-sequenced stool samples, the application provides **three pre-loaded demo profiles** in `data/demo_profiles/`:

1. **`demo_crc_sample.csv` (High CRC-Associated Pattern):**
   - Held-out patient sample exhibiting pronounced *Fusobacterium nucleatum* and *Peptostreptococcus stomatis* abundance.
   - Predicted probability: **~0.81** (Elevated microbial pattern).
2. **`demo_inconclusive_sample.csv` (Borderline / Abstention Pattern):**
   - Sample with ambiguous microbial signatures falling directly inside the `[0.425, 0.525]` uncertainty band.
   - Demonstrates the calibrated abstention engine and non-diagnostic safety advisory.
3. **`demo_control_sample.csv` (Healthy-Like Pattern):**
   - Sample enriched with *Faecalibacterium prausnitzii* and depleted in oral pathogens.
   - Predicted probability: **~0.21** (Healthy-like microbial pattern). Demonstrates that red-flag symptoms still trigger urgent medical escalation despite a low microbial score.

For custom testing, refer to the [Input Contract Specification](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/docs/INPUT_CONTRACT.md) or generate a valid CSV template via:
```powershell
python scripts/make_input_template.py
```

---

## 7. Documentation Index

| Specification | Description |
| :--- | :--- |
| [PRD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/PRD.md) | Product scope, functional requirements (FR-*), non-functional requirements (NFR-*), and priorities. |
| [ARCHITECTURE.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/ARCHITECTURE.md) | System architecture diagrams, module boundaries, data contracts, and state machines. |
| [RULES.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/RULES.md) | Scientific integrity rules, anti-leakage policies, and clinical non-diagnostic boundaries. |
| [MODEL_CARD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/MODEL_CARD.md) | Mitchell et al. format model card with full measured metrics, calibration curves, and hashes. |
| [DATA_CARD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/DATA_CARD.md) | Gebru et al. format dataset card detailing provenance, audit findings, and exclusion policies. |
| [TESTING.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/TESTING.md) | Master testing protocol, test suite mapping, and phase release gate verification table. |
| [SECURITY.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/SECURITY.md) | Threat modeling, formula injection defense, PII scrubbing, and vulnerability disclosure. |
| [DEPLOYMENT.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/docs/DEPLOYMENT.md) | Docker multi-stage containerization, GCP Cloud Run architecture, and Nginx crawler defense. |
| [DEMO_WALKTHROUGH.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/docs/DEMO_WALKTHROUGH.md) | Step-by-step judge and reviewer presentation script using the pre-loaded demo profiles. |
| [PITCH_PRESENTATION.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/reports/pitch_presentation.md) | Comprehensive hackathon pitch brief, executive summary, and clinical impact roadmap. |
| [MEMORY.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/MEMORY.md) | Living verified project state and artifact traceability index. |
| [DECISIONS.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/DECISIONS.md) | Architectural Decision Records (ADRs D-001 through D-017). |

---

## 8. Data & Model Provenance

- **Source Dataset:** MetaGenoPolis v16.0 — *Taxonomic profiles, functional profiles and manually curated metadata of human fecal metagenomes from public projects coming from colorectal cancer studies*.
- **Persistent Identifier (DOI):** [https://doi.org/10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E)
- **Licensing:** Etalab Open License 2.0 (compatible with CC-BY).
- **Cryptographic Artifact Manifest:**
  - Production Model: `models/final/final_model_pipeline.joblib` (SHA-256: `efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5`)
  - Feature Schema Contract: `models/final/feature_schema.json` (SHA-256: `ad9e68ef332bca574578b88dff50c4bb7c4e519e5d4cb5f4be8a8818a7a2fa9e`)
  - Test Lock Record: `reports/test_lock.json` (SHA-256: `209aae3885a08ae8ee3efcf9ffad9547cb0cebe8470a6c0d8df3d27464010b4c`)

---

## 9. License

This repository is licensed strictly for **academic and research demonstration purposes**. See [RULES.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/RULES.md) for clinical safety and intellectual property guidelines.

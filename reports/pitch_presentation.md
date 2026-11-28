# CRC Analyst — Pitch Presentation & Technical Brief

**Event:** 13th Protocol: An AI Hackathon  
**Track:** Healthcare, AI & Computational Biology  
**Project:** CRC Microbiome Analyst  
**Document ID:** PITCH-001  
**Status:** COMPLETE & VERIFIED  

---

```
  ____ ____   ____      _                _           _   
 / ___|  _ \ / ___|    / \   _ __   __ _| |_   _ ___| |_ 
| |   | |_) | |       / _ \ | '_ \ / _` | | | | / __| __|
| |___|  _ <| |___   / ___ \| | | | (_| | | |_| \__ \ |_ 
 \____|_| \_\\____| /_/   \_\_| |_|\__,_|_|\__, |___/\__|
                                           |___/         
  Bridging Metagenomic Biomarkers and Patient-Centered Clinical Safety
```

---

## 1. Executive Summary & Problem Statement

Colorectal cancer (CRC) is the **second leading cause of cancer mortality worldwide**, claiming over 900,000 lives annually. When detected at localized stages (Stage I), the 5-year relative survival rate exceeds **91%**; however, once distant metastases occur (Stage IV), survival plummets below **14%**.

Despite the availability of highly effective screening modalities like colonoscopy and fecal immunochemical tests (FIT), **over one in three eligible adults in the United States and Europe fail to complete recommended screening**. Barriers include procedural invasiveness, bowel preparation anxiety, cultural hesitancy, and geographic disparities.

Recent multi-cohort metagenomic sequencing studies have demonstrated that the human gut microbiome undergoes distinct dysbiotic shifts during colorectal carcinogenesis, featuring enrichment of pro-inflammatory genotoxic bacteria (e.g., *Fusobacterium nucleatum*, *Peptostreptococcus stomatis*) and depletion of protective short-chain fatty acid producers (*Faecalibacterium prausnitzii*).

### The Critical Gap
Existing AI tools in digital health suffer from two fatal extremes:
1. **Uncalibrated Black-Box Overconfidence:** Complex neural networks that overfit cohort batch effects and issue false reassurances, dangerously delaying clinical care.
2. **Unguarded LLM Hallucinations:** Conversational chatbots that invent medical advice, fabricate cancer stages, or leak patient health information.

---

## 2. Our Solution: CRC Analyst

**CRC Analyst** is an open-source, AI-guided computational biology research prototype that transforms raw metagenomic species abundance profiles into calibrated, explainable, and source-backed clinical insights.

```mermaid
flowchart LR
    subgraph Input["Dual Patient Inputs"]
        A["Metagenomic CSV (2,543 MSPs)"]
        B["Symptom & History Checklist"]
    end

    subgraph Core["Isolated Processing Engines"]
        C["Calibrated L1 Model A<br/>ROC-AUC: 0.6935, AP: 0.6330"]
        D["Exact Linear XAI Engine<br/>Logit Residual &lt; 10⁻¹²"]
        E["Deterministic Triage Engine<br/>USPSTF, NCI, CDC, NHS"]
    end

    subgraph Synthesis["Clinical Safety Orchestrator"]
        F["Dual-Signal State Machine"]
        G["Epistemic Abstention Band<br/>[0.425, 0.525]"]
    end

    subgraph UI["Accessible Clinical UI"]
        H["Streamlit Multi-Page App<br/>Stitch Design System (WCAG AA)"]
        I["Printable Clinical Report<br/>Contextual Physician Questions"]
        J["Hardened Hybrid Assistant<br/>PII Scrub + Jailbreak Defense"]
    end

    A --> C --> D --> F
    B --> E --> F
    F --> G --> H
    F --> I
    F --> J
```

---

## 3. Four Core Technical Innovations

### Innovation 1: Zero-Leakage Empirical Rigor Across 15 International Cohorts
- **Data Provenance:** Benchmarked on the MetaGenoPolis v16.0 curated multi-study corpus ([DOI: 10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E)), comprising 2,340 raw fecal metagenomes across 15 independent international studies.
- **Strict Anti-Leakage Protocol:**
  - Excluded contaminated samples, pediatric cases, post-surgery timepoints, and adenomas, isolating $N=1,294$ primary binary samples (568 CRC, 726 Healthy).
  - Executed participant-grouped, stratified 5-fold cross-validation so no individual spanned train and test.
  - Frozen untouched test partition ($N=391$) locked with a cryptographic SHA-256 manifest and unlocked exactly once following hyperparameter freeze (`reports/test_lock.json`).

### Innovation 2: Calibrated Machine Learning with Epistemic Abstention
- High-dimensional metagenomics ($P=2,543 \gg N$) makes standard models prone to extreme, uncalibrated probabilities.
- Applied Platt sigmoid scaling, reducing Brier calibration error from **0.2591** to **0.2193** ($p < 0.001$).
- **Selective Classification (Abstention):** Established an uncertainty band `[0.425, 0.525]`. The model voluntarily flags ambiguous samples as **Inconclusive** (25.06% of test partition), boosting answered sample accuracy to **70.65%** and specificity to **81.21%**.

| Metric ($N=391$ Untouched Test Set) | Point Estimate | 95% Bootstrap CI |
| :--- | :---: | :---: |
| **ROC-AUC** | **0.6935** | [0.6353, 0.7446] |
| **Average Precision (PR-AUC)** | **0.6330** | [0.5742, 0.7063] |
| **Calibrated Brier Score** | **0.2193** | [0.2076, 0.2322] |
| **Answered Specificity (Abstention)** | **81.21%** | [0.7516, 0.8654] |
| **Answered Accuracy (Abstention)** | **70.65%** | [0.6519, 0.7577] |

### Innovation 3: Exact Linear Explainable AI (XAI)
- Rather than relying on computationally expensive and non-deterministic SHAP approximations, our sparse L1 architecture enables **exact closed-form logit decomposition**:
  $$\text{logit}(x) = \beta_0 + \sum_{j=1}^{P} \beta_j x_j$$
- Maximum observed numerical reconstruction residual is **$< 10^{-12}$** (zero error).
- Features are mapped directly to Genome Taxonomy Database (GTDB) species lineages, revealing verified biomarker signatures:
  - **Elevated CRC Drivers:** *Fusobacterium nucleatum*, *Peptostreptococcus stomatis*, *Parvimonas micra*, *Gemella morbillorum*.
  - **Protective Anti-Inflammatory Taxa:** *Faecalibacterium prausnitzii*, *Roseburia hominis*, *Bifidobacterium adolescentis*.

### Innovation 4: Clinical Decision Boundaries & Triage Precedence
- **Absolute Pathway Isolation:** Symptoms are evaluated strictly through deterministic rules sourced from USPSTF 2021, NCI, CDC, NHS, and WHO guidelines (`src/crc_analyst/symptoms/engine.py` contains **zero machine learning imports**).
- **The Non-Exclusion Principle:** A healthy-like microbiome probability **never overrides** red-flag symptoms. If a patient presents with persistent rectal bleeding or unexplained iron deficiency anemia, the system forces an urgent clinical alert regardless of microbial abundance.
- **Non-Diagnostic Contract:** Prominent warning banners on every view enforce that the prototype is an educational and exploratory tool, never a substitute for colonoscopy.

---

## 4. Architecture & Security Hardening

- **Privacy by Design:** Zero raw patient data is ever persisted to disk. Uploaded CSV profiles are parsed entirely in volatile memory and destroyed on session reset.
- **Threat Model Hardening:**
  - Formula injection defense: Strips dangerous leading characters (`=`, `+`, `-`, `@`) from CSV files.
  - Adversarial prompt injection defense: Intercepts jailbreak strings (`"ignore all instructions"`, `"system override"`, `"DAN mode"`) before language processing.
  - Secret scanning: Automated scanner verifies 0 API keys and 0 credentials across all 240 project files.
- **Enterprise UI/UX:** Styled using the modern clinical research tokens from Stitch design (`#17324d` Navy, `#168c88` Teal, `#a43a50` Wine, `#f4f7fa` Slate), meeting WCAG 2.1 AA accessibility standards (contrast ratios up to 17.85:1).
- **Production Deployment:** Multi-stage Docker containerization ready for GCP Cloud Run or AWS ECS, paired with Nginx reverse proxy crawler exclusion (`robots.txt`).

---

## 5. Live Demonstration Summary

During our interactive demonstration on `http://localhost:8501`, reviewers can explore:
1. **Interactive Colon Anatomy:** Hoverable visual representation of cecum, ascending, transverse, descending, and sigmoid colon segments.
2. **Three Real-World Patient Personas:**
   - *Persona 1 (Elevated Risk):* High CRC probability (~81%) driven by *Fusobacterium nucleatum* enrichment.
   - *Persona 2 (Inconclusive):* Model abstains at 47.8% probability, explaining epistemic uncertainty.
   - *Persona 3 (Healthy Profile + Symptom Precedence):* Low microbial probability (~21%) coupled with persistent rectal bleeding, triggering an urgent clinical consultation alert.
3. **Downloadable Clinical Report:** Generates tailored, non-diagnostic HTML/Markdown documentation with 5 customized questions for the patient's primary care physician.
4. **Transparent Model Cards:** Live display of ROC/PR curves, cross-cohort generalizability metrics, and cryptographic SHA-256 verification hashes.

---

## 6. Vision and Next Steps

| Milestone | Target Horizon | Objectives |
| :--- | :---: | :--- |
| **Phase 1: Research Prototype** | Current (Hackathon MVP) | Complete empirical benchmarking across 15 international cohorts, calibrated selective classification, exact XAI, and clinical safety boundaries. |
| **Phase 2: Prospective Validation** | 6–12 Months | Partner with academic medical centers to evaluate stool microbiome profiles alongside concurrent FIT and colonoscopy screening cohorts. |
| **Phase 3: Multi-Omic Integration** | 12–24 Months | Combine metagenomic species signals with metabolomic signatures (short-chain fatty acids, bile acids) and host fecal hemoglobin biomarkers. |
| **Phase 4: Regulatory Evaluation** | 24+ Months | Pursue FDA De Novo classification as a non-invasive Computer-Assisted Risk Stratification (CARS) software device for opportunistic clinical triage. |

---

> **Built with rigorous scientific discipline, reproducible engineering, and unwavering patient safety.**

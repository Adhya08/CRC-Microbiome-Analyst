# CRC Analyst — Colorectal Cancer Microbiome Research Prototype

[![Project Status: Planning](https://img.shields.io/badge/Status-Planning_Stage-blue.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/MEMORY.md)
[![Phase: Prompt 00](https://img.shields.io/badge/Phase-Prompt_00_Governance-green.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/TASKS.md)
[![License: Research Prototype](https://img.shields.io/badge/License-Research_Only-orange.svg)](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/RULES.md)

---

## 1. Project Overview

**CRC Analyst** is an AI-guided computational biology research prototype designed to investigate machine learning classification of human fecal microbiome abundance profiles into **CRC-associated** and **healthy-like** patterns, alongside an independent, source-backed **symptom guidance** module.

Developed as an MVP for *13th Protocol: An AI Hackathon*, CRC Analyst explores the intersection of metagenomic biomarkers, explainable AI (XAI), and clinical decision safety guardrails.

> [!CAUTION]
> **RESEARCH PROTOTYPE ONLY — NOT A CLINICAL DIAGNOSTIC TOOL**  
> CRC Analyst is strictly an experimental research and educational tool. It does **not** provide a medical diagnosis of colorectal cancer or polyps, does not predict future cancer risk, and is not a substitute for clinical screening (such as colonoscopy or fecal immunochemical testing).  
> **A "healthy-like" classification does not rule out colorectal cancer.** Anyone experiencing persistent symptoms or gastrointestinal distress should immediately consult a qualified physician.

---

## 2. Key Architecture and Product Features

- **Educational Exploration:** Comprehensive overview of CRC biology, stages 0–IV (educational awareness only; never infers user stage), and standard screening modalities.
- **Two Independent Pathways:**
  1. *Symptom Guidance Questionnaire:* Deterministic clinical decision rules linking user symptoms to authoritative medical guidelines with urgent-care escalation rules.
  2. *Microbiome Profile Analysis:* Upload and validation of laboratory-processed Metagenomic Species Pan-proteome (MSP) CSV profiles, evaluated by regularized machine learning pipelines (Model A baseline; optional Model B with demographics).
- **Strict Pathway Isolation:** Symptoms do not gate microbiome analysis. Self-reported symptoms never feed into the microbiome prediction model.
- **No Combined Risk Score:** Separate findings panels ensure no mathematically unsupported composite "cancer risk score" is ever computed.
- **Explainable AI (XAI):** Mathematically verified per-sample feature contributions mapped to GTDB taxonomy species annotations, emphasizing statistical association over biological causation.
- **Hybrid Assistant:** Offline-first architecture featuring safety checks, structured report QA, local TF-IDF intent matching, and an optional, consent-gated external LLM with strict health-data minimization.

---

## 3. Current Project Status

- **Current State:** **Planning and Governance Phase (Prompt 00 Complete).**
- **Verified Deliverables:** Comprehensive governance framework established (PRD, Architecture, Rules, Data Card, Model Card, Testing, Security).
- **Data & Model Status:** Public dataset identified (MetaGenoPolis V16.0, DOI: 10.57745/7IVO3E). All reported sample counts are classified as `"reported, not verified"`. No machine learning models have been trained; all performance metrics are formally `"not yet measured"`.

---

## 4. Documentation Index

Every contributor and autonomous coding agent must review the project specifications before making code changes:

| Document | Purpose |
| :--- | :--- |
| [PRD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/PRD.md) | Product scope, functional requirements (FR-*), non-functional requirements (NFR-*), and priorities. |
| [AGENTS.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/AGENTS.md) | Mandatory operating instructions for AI coding agents, reading order, and phase gates. |
| [DESIGN.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/DESIGN.md) | Research UI design system, light color tokens, WCAG 2.1 AA contrast pairs, and page blueprints. |
| [ARCHITECTURE.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/ARCHITECTURE.md) | System diagrams, module boundaries, data contracts, and state machines. |
| [RULES.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/RULES.md) | Scientific integrity standards, anti-leakage rules, clinical boundaries, and claim traceability. |
| [MEMORY.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/MEMORY.md) | Living verified project state, completed work with evidence, and artifact map. |
| [DECISIONS.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/DECISIONS.md) | Numbered Architectural Decision Records (ADRs D-001 through D-012). |
| [TASKS.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/TASKS.md) | Master dependency checklist (Prompts 00–15) and requirement traceability matrix. |
| [DATA_CARD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/DATA_CARD.md) | Source data provenance, reported vs verified counts table, and audit checklist. |
| [MODEL_CARD.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/MODEL_CARD.md) | Intended use, prohibited use, evaluation design, and unmeasured metric placeholders. |
| [TESTING.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/TESTING.md) | Unit, integration, fidelity, accessibility testing protocols, and release gates. |
| [SECURITY.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/SECURITY.md) | Threat model (uploads, formula injection, prompt injection), privacy, and disclosure policy. |
| [CHANGELOG.md](file:///c:/Users/adhya/Documents/CRC-Microbiome-Analyst/CHANGELOG.md) | Dated, verified change log entries. |

---

## 5. Execution and Run Commands

> [!NOTE]
> Application execution commands are currently **NOT YET AVAILABLE** pending environment setup and dependency verification in Prompt 01.

Once Prompt 01 establishes the reproducible environment, canonical commands will be verified:
- Run environment check: `python scripts/check_env.py` (To be verified in P01)
- Run unit test suite: `pytest -v tests/` (To be verified in P01)
- Launch Streamlit application: `streamlit run app/Home.py` (To be verified in P13)

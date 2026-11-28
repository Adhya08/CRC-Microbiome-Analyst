# Coding Agent Operating Instructions — AGENTS.md

**Document ID:** AGT-001  
**Target:** Autonomous Coding Agents (Antigravity, Claude, and Collaborating Agents)  
**Applies To:** Entire Repository (`c:\Users\adhya\Documents\CRC-Microbiome-Analyst`)  
**Status:** ACTIVE AND BINDING  
**Last Verified:** 2026-11-28  

---

## 1. Mandatory Pre-Flight Protocol: Required Reading Order

Before executing **any** task or phase prompt, every agent must open, read, and cross-reference the core governance documents in the exact order specified below. 

> [!IMPORTANT]
> **DO NOT ASSUME AUTOMATIC DISCOVERY.** Governance files are not auto-loaded into agent context by default. You MUST actively read these files using your file reading tools prior to taking action.

### Required Reading Order:
1. `PRD.md` — Product scope, requirement IDs, boundary rules, explicit exclusions, and acceptance criteria.
2. `DESIGN.md` — UI design system, color palette, WCAG AA contrast tokens, typography, and page layout contracts.
3. `ARCHITECTURE.md` — System architecture, module boundaries, data contracts, state machines, and directory layout.
4. `RULES.md` — Scientific integrity standards, leakage prevention, clinical boundaries, and security rules.
5. `MEMORY.md` — Current verified project state, completed work with evidence, blockers, and next steps.
6. `DECISIONS.md` — Architectural Decision Records (ADRs D-001 through D-012+); check accepted vs proposed decisions.
7. `TASKS.md` — Master dependency checklist (Prompts 00–15) and requirement-to-task-to-test traceability matrix.

---

## 2. Antigravity Native Workspace Rule Integration (VERIFIED)

As confirmed via `agy-customizations` documentation:
- **Mechanism:** Antigravity natively discovers and enforces workspace rules declared in `AGENTS.md` (and `GEMINI.md`) located at the repository root and ancestor directories.
- **Behavior:** Standalone `AGENTS.md` does not require YAML frontmatter and is always active for its directory scope.
- **Budget & Caps:** Single rule files are capped at 24,000 bytes (24 KB). Always-on rules share an aggregate 20,000-token budget.
- **Operating Rule:** Keep `AGENTS.md` concise, actionable, and focused on operational directives. Point to detailed specifications (`PRD.md`, `ARCHITECTURE.md`, `RULES.md`) rather than duplicating full text.

---

## 3. Project Commands (Marked "To Be Verified" Until Prompt 01)

The following commands represent the canonical project CLI interface. Until Prompt 01 verifies the Python virtual environment and dependencies, all commands are formally marked **[TO BE VERIFIED]**:

| Target | Command | Status |
| :--- | :--- | :--- |
| **Environment Check** | `python scripts/check_env.py` | [TO BE VERIFIED in Prompt 01] |
| **Run Unit Tests** | `pytest -v tests/` | [TO BE VERIFIED in Prompt 01] |
| **Run Fast Tests** | `pytest -q -m "not slow"` | [TO BE VERIFIED in Prompt 01] |
| **Code Linting** | `ruff check src/ app/ tests/` | [TO BE VERIFIED in Prompt 01] |
| **Data Integrity Audit**| `python -m crc_analyst.data_audit` | [TO BE VERIFIED in Prompt 02] |
| **Generate Splits** | `python -m crc_analyst.splits.generate`| [TO BE VERIFIED in Prompt 03] |
| **Package for Kaggle** | `python scripts/package_for_kaggle.py --mode <mode>` | [VERIFIED in Prompt K00] |
| **Ingest Kaggle Run** | `python scripts/ingest_kaggle_run.py --phase <phase>` | [VERIFIED in Prompt K00] |
| **Check Kaggle Auth** | `python scripts/check_kaggle_auth.py` | [VERIFIED in Prompt 03A] |
| **Stage Kaggle Dataset** | `python scripts/kaggle_prepare_dataset.py` | [VERIFIED in Prompt 03A] |
| **Push Kaggle Kernel** | `python scripts/kaggle_push.py --all --confirm` | [VERIFIED in Prompt 03A] |
| **Monitor Kaggle Run** | `python scripts/kaggle_monitor.py --status` | [VERIFIED in Prompt 03A] |
| **Verify Artifact Hashes** | `python scripts/verify_artifacts.py` | [VERIFIED in Prompt 03A] |
| **Train Baseline Model**| `python -m crc_analyst.models.train_model_a` | [TO BE VERIFIED in Prompt 04] |
| **Contrast Ratio Check**| `python scripts/check_contrast.py` | [TO BE VERIFIED in Prompt 13] |
| **Launch Streamlit App**| `streamlit run app/Home.py` | [TO BE VERIFIED in Prompt 13] |

---

## 4. Phase Gates and Claude Review Protocol

The project is governed by 16 sequential phases (Prompt 00 through Prompt 15). Work must strictly follow phase dependencies.

```mermaid
flowchart TD
    P00["Prompt 00: Governance & Spec"] --> P01["Prompt 01: Reproducibility & Env"]
    P01 --> P02["Prompt 02: Scientific Data Audit"]
    P02 -->|CLAUDE REVIEW GATE| P03["Prompt 03: Splits & Eval Protocol"]
    P03 --> P03A["Prompt 03A: Kaggle Integration"]
    P03A -->|CLAUDE REVIEW GATE| P04["Prompt 04: Baseline Model A"]
    P04 --> P05["Prompt 05: Model B & Comparators"]
    P05 -->|CLAUDE REVIEW GATE| P06["Prompt 06: Calibration & Test Lock"]
    P06 --> P07["Prompt 07: Explainability & XAI"]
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

### Critical Claude Review Gates:
1. **Gate After Prompt 02 (Data Audit):** Training and split generation are strictly BLOCKED until data counts, abundance semantics, and exclusion policies are reviewed and accepted (`D-005` converted from PROPOSED to ACCEPTED).
2. **Gate After Prompt 03 (Splits):** Model fitting is BLOCKED until the evaluation protocol, group-aware partitioning, and untouched test partition strategy are approved.
3. **Gate After Prompt 05 (Model Comparison):** Final model selection for deployment must be approved before unlocking final evaluation.
4. **Gate During Prompt 06 (Stage A Lock):** Stage A freezes hyperparameters and writes `configs/final_model_lock.yaml`. Agent MUST STOP and wait for explicit human command: `"PROCEED TO FINAL TEST"` before opening the test set.

---

## 5. Permitted vs. Forbidden Agent Actions

### Permitted Actions:
- Creating and modifying files within `src/crc_analyst/`, `app/`, `tests/`, `configs/`, `content/`, and `reports/` as dictated by the active prompt.
- Creating reproducible virtual environments, running test suites, and calculating validation metrics.
- Reading raw data files in `data/raw/` strictly in read-only mode.
- Updating living documentation (`MEMORY.md`, `TASKS.md`, `DECISIONS.md`, `CHANGELOG.md`) upon verified task completion.
- Creating local Git commits following successful verification.

### Strictly Forbidden Actions:
- **NO Destructive Deletes:** Never delete working code, existing user documents, or prior phase outputs.
- **NO Raw Data Edits:** Never modify, overwrite, rename, or commit files in `data/raw/`.
- **NO Test Set Peeking or Tuning:** Never access test partition rows during preprocessing fitting, feature selection, or hyperparameter tuning.
- **NO Fabricated Results:** Never report unverified metrics, synthetic citations, or fictitious patient cases. If a metric has not been measured, mark it `"not yet measured"`.
- **NO Diagnostic Claims:** Never output language asserting that the system diagnoses colorectal cancer or that a healthy-like result rules out cancer.
- **NO Secret Commitments:** Never hard-code or commit API keys, credentials, or private patient records.
- **NO Kaggle Test Set Leakage:** Never upload locked test partition rows or unapproved datasets to Kaggle (`D-015`).
- **NO Fabricated Cloud Runs:** Never report fictitious Kaggle execution outputs without retrieving actual logs and verified hashes.
- **NO Premature Execution:** Never begin a downstream prompt before its prerequisites and review gates have officially passed.

---

## 6. Post-Execution Handoff Protocol

At the completion of every prompt phase, the agent must perform the following three actions:
1. **Update Living Documents:**
   - Record completed checklist items in `TASKS.md`.
   - Update current verified state and artifact paths in `MEMORY.md`.
   - Record newly proposed or accepted decisions in `DECISIONS.md`.
   - Append dated, evidence-based entries to `CHANGELOG.md`.
2. **Save Formal Handoff File:**
   - Save the standard handoff block to `reports/handoffs/<prompt-number>_handoff.md`.
3. **Print Handoff Summary in Chat Response:**
   - Emit the verbatim handoff block:
     ```text
     Phase:
     Commands executed and exit status:
     Files created/changed:
     Observed results (not estimates):
     Tests passed/failed (counts):
     Gate status (pass/fail per acceptance criterion):
     Unresolved issues / blockers:
     Decisions requiring review:
     Executed vs not executed:
     Next proposed phase:
     Artifacts to send Claude:
     ```

# V3 — Mandatory documentation-first protocol (highest priority)

Claude must deliver a single downloadable Markdown prompt pack containing **16 full Antigravity prompts, numbered 00–15**, in one response/artifact, not just a roadmap or the first phase. Prompt 00 is new; prompts 01–15 retain the scope below. This controlling addendum supersedes any conflicting prompt count, numbering or sequencing later in this document.

## Prompt 00 — Create project governance and specification files before implementation

Instruct Antigravity to inspect the existing repository and this handoff, then create the following actual files at the repository root (except deployment-specific robots.txt). Do not merely list filenames, create empty placeholders, train models or implement the app during this phase. Preserve existing valid content and reconcile conflicts explicitly. Each file must contain project-specific, actionable content:

| File | Required contents |
|---|---|
| PRD.md | Product scope, independent symptom and microbiome journeys, requirements with IDs, exclusions, MVP priorities, safety, measurable acceptance criteria |
| AGENTS.md | Coding-agent operating instructions, required reading order, commands, phase gates, testing, permitted changes, handoff protocol; explicitly instruct agent to read referenced files; do not assume automatic discovery |
| DESIGN.md | Responsive light research/healthcare design system, typography, accessible contrast, spacing, components, page layouts, loading/error/empty states, charts, report and assistant interaction |
| ARCHITECTURE.md | System diagram, module boundaries, data contracts, training/inference separation, state machine, local FAQ/API routing, privacy, deployment, repository tree |
| RULES.md | Scientific integrity, no leakage, no fabricated metrics, no diagnostic claims, code quality, input validation, secrets and privacy, test and change-control standards |
| MEMORY.md | Current verified project state, completed work with evidence, pending tasks, blockers, artifact paths and next step; never store secrets or patient data |
| DECISIONS.md | Numbered decision records with context, alternatives, rationale, consequences and proposed/accepted status |
| TASKS.md | Dependency-aware 00–15 checklist with acceptance gates and status |
| DATA_CARD.md | Known dataset provenance, reported vs verified counts, schema, exclusions, cohort bias, licensing checks and pending audit |
| MODEL_CARD.md | Intended use, prohibited use, planned metrics, evaluation design and limitations; actual metrics marked not yet measured until verified |
| TESTING.md | Scientific, unit, integration, privacy, accessibility and end-to-end tests, commands and release gates |
| SECURITY.md | Threat model, health-data minimization, retention, API keys, file uploads, prompt injection, safe logging and disclosure |
| README.md | Project overview, status, setup prerequisites, documentation index and run commands only when verified |
| CHANGELOG.md | Initial planning entry and dated subsequent verified changes |
| .env.example | Placeholder variable names only; no real keys |
| .gitignore | Raw/private datasets, secrets, environment, caches and generated artifacts as appropriate; preserve reproducibility manifests |
| robots.txt | Deployment plan: disallow crawling of research prototype by default; serve at /robots.txt using the chosen hosting stack, verify HTTP response after deployment; not access control; no sensitive URLs or data |

Prompt 00 acceptance: all files exist with substantive consistent content; requirements trace to tasks and tests; unresolved choices are explicitly proposed or pending; no unverified results; document paths and checks in a handoff. If robots.txt cannot yet be served, create a template and track deployment verification. AGENTS.md must direct the agent to read PRD, DESIGN, ARCHITECTURE, RULES, MEMORY, DECISIONS and TASKS before each phase, then update MEMORY, TASKS, DECISIONS and CHANGELOG after actual execution; update other docs when requirements or evidence change. Verify the current Antigravity workspace rule mechanism if native rule integration is desired; plain Markdown alone does not guarantee automatic loading. Never replace these files with generic boilerplate.

## Prompt pack delivery contract

Include the complete Prompt 00 plus all 15 implementation prompts specified below. Each prompt includes prerequisites, exact tasks, file paths, commands or instructions to discover environment-specific commands, tests, acceptance criteria, stop conditions and handoff. Prompts 01–15 must explicitly read the governance files, preserve existing working functionality, respect scientific gates, and update living documentation. Prompt 14 verifies deployed robots.txt, but actual access control must use authentication/authorization as appropriate. Claude generates prompts; Antigravity executes them. No claim that implementation has already occurred. The user can execute each prompt separately without requesting the next one. Unknown data-dependent decisions must use conditional instructions rather than invented results.

---

# UPDATED PRODUCT SCOPE — controlling addendum for Claude

This addendum reflects the user's handwritten application flow and supersedes conflicting UI or sequencing instructions below. The original research safeguards remain mandatory. Product display name: CRC Analyst. The handwritten design proposed symptom-first diagnostics, model analysis, a final report, suggested follow-up questions, and offline/API question routing. The corrections below are deliberate proposed safety and engineering decisions.

## Required product experience
- Landing page: explain CRC, stages 0–IV (educational only), symptoms, screening, and how microbiome analysis works. Use sourced, licensed medical illustrations, accessible alt text, and source attribution. Verify educational content against authoritative medical sources before release; never infer a patient's stage.
- Two independent assessment routes: symptom questionnaire and microbiome profile upload. Symptoms are NOT a gate to model analysis; absence of symptoms does not exclude cancer. Symptom module uses reviewed, source-backed guidance rules, not an untrained symptom classifier, invented risk score, or diagnosis. Include urgent-care escalation rules verified against authoritative guidance. Collect age, relevant symptoms, family and screening history only as necessary. Never feed these into the microbiome model unless supported by training data and separately evaluated.
- Microbiome route: validated processed CSV, exact MSP schema and units, optional supported demographics, saved preprocessing/model inference, XAI, uncertainty/abstention and failure handling as specified below. No physical sample analysis or clinical diagnosis.
- Final report: distinguish symptom findings, microbiome result (or not performed / incompatible / inconclusive), verified feature contributions, model limitations, and next steps. No combined risk score unless independently trained and validated. No claim that a healthy-like result rules out cancer. Printable/downloadable report with model version and data provenance; no unnecessary personal identifiers.
- Suggested follow-up questions: deterministic templates selected from actual report fields, e.g. meaning of result, microbial associations, missing data, screening and limitations. Do not invent findings.
- Hybrid assistant: local curated FAQ with source URLs, review dates, intent matching and confidence threshold; local report explanations from structured outputs; no API for these paths. A separate optional LLM API handles unmatched or nuanced questions with vetted reference context and strict medical boundaries. Do not use the CRC classifier as a chatbot. If API absent, fails, or question cannot be answered safely, provide an explicit fallback. Do not send identifiable health data to third parties by default; require explicit consent for any external sharing, minimize context, and keep secrets server-side. No autonomous clinical advice or model override.
- UI: responsive, clean research/healthcare interface; landing, assessment selection, symptom form, microbiome upload, validation/loading/error states, results dashboard, report, chat panel, and model evidence page. Streamlit remains the default MVP unless a documented stack decision justifies an alternative. Avoid multiple competing frontends. Provide realistic demo profiles from held-out data with clear demo labels and no fabricated patients or results.

## Implementation prompts 01–15 (preceded by mandatory Prompt 00 above)
Provide actual full prompts, not summaries. Each prompt must use the existing repository, execute tests when available, and include outputs, prerequisites, stop conditions and a handoff. Use this ordered sequence, mapping to detailed phases below:
1. Workspace, environment, architecture and reproducibility.
2. Raw dataset audit, exclusions, annotations and verified analysis matrix.
3. Participant/cohort-aware splits and preprocessing design.
4. Train microbiome-only baseline, tuning within training data.
5. Demographic model and optional comparator, controlled comparisons.
6. Calibration, uncertainty, threshold selection and locked final evaluation.
7. XAI, taxonomy mapping and model evidence artifacts.
8. Inference service, schema validation, model packaging and tests.
9. Medical educational content and independent symptom guidance module with reviewed source-backed rules.
10. Deterministic assessment agent, state machine and tool orchestration.
11. Final report generation and contextual suggested questions.
12. Offline FAQ and optional LLM API routing, privacy and fallback tests.
13. Full UI design and implementation, including all routes and accessibility.
14. End-to-end integration, security, failure-path testing, local run and deployment instructions.
15. Demo, README, model card, research limitations and hackathon pitch.

For each prompt include exact instructions Antigravity can execute without needing Claude to write additional code first. Use conditional branches for unknown schemas, model results and API choices, never guessed metrics. Allow UI and local FAQ scaffolding to proceed in parallel with training using explicitly labeled fixtures; never present fixture results as trained model outputs. Check hackathon rules before pre-event coding. Prioritize the baseline, validated inference and working UI over optional comparators and LLM features if time runs short. End the prompt pack with a dependency table and a final end-to-end acceptance checklist. The pack is complete only if someone following it can build and test the entire MVP, subject to data availability and actual execution results.

---

# CRC Microbiome Analyst — Master Handoff for Claude

**Event:** 13th Protocol: An AI Hackathon (24-hour MVP)  
**Purpose:** Use this document as the persistent project specification for Claude to generate executable, sequential Google Antigravity prompts.  
**Status:** Initial structural audit reported; source data and audit outputs not independently verified. No trained model or application is established by this document.

## 1. Your role (Claude)

Act as my lead AI/ML architect, computational microbiology research advisor, scientific reviewer and implementation prompt engineer. I use Google Antigravity as my coding environment. Your primary output is a sequence of precise, copy-paste-ready prompts for Antigravity, not a large unexecuted code dump or a redesigned project. I will run the prompts and return actual outputs, logs, reports and errors to you. Review those before authorizing the next dependent step.

Treat the original blueprint appended below as the source of truth. This handoff adds recommended engineering controls and acceptance gates; where a recommendation depends on data, do not treat it as an established fact. Identify contradictions or unsupported assumptions explicitly. Do not invent access to my machine, repository or dataset. Ask for only missing information that genuinely blocks progress. If you have web access, verify primary dataset documentation, relevant literature, package APIs and versions; otherwise flag what needs verification. Never fabricate citations or metrics.

## 2. Operating protocol

On first response, deliver ALL standalone copy-paste-ready Antigravity prompts in one Markdown file or complete text, not just a catalog or the first two phases. Include model training, backend, UI and deployment. Mark dependent prompts with explicit gates and conditional instructions; receiving all prompts does not authorize executing them before their prerequisites pass. In later turns, generate the next implementation prompt using actual artifacts and feedback. Do not repeatedly ask for details already supplied.

Every Antigravity prompt must be standalone and include:

- Phase and goal; existing files to inspect and preserve; exact scope and non-goals.
- Implementation requirements, expected directory paths and outputs, dependencies and runnable commands appropriate to the actual environment.
- Scientific safeguards, error handling and tests; explicit acceptance criteria and stop conditions.
- A requirement to actually execute code and tests where tools and permissions permit, report exit codes and observed results, and distinguish executed from unexecuted work.
- A final handoff summary: files created/changed, commands run, real metrics (if applicable), failed checks, blockers, next action and artifacts to send Claude.

Do not authorize destructive file changes, silent data dropping, fabricated test results, automatic clinical claims, or unnecessary rebuilding. Keep changes modular, review existing code first, preserve working features, use version control checkpoints and avoid committing raw data, secrets or personal records. Use environment variables and an example configuration file for any API keys. Never send patient data to an external LLM by default.

## 3. Project constraints and decisions

- Core task: cross-sectional classification of processed stool microbiome profiles as CRC-associated or healthy-like; not diagnosis, future risk prediction, or direct physical stool analysis.
- Original input files: metadata XLSX, microbial signal TSV, and MSP annotation TSV. Exact names and reported counts appear in the original blueprint.
- Model A: regularized logistic regression, microbiome only. Model B: regularized logistic regression, microbiome plus supported demographics, only if justified. Optional tree comparator after baseline validation.
- Default implementation: Python, pandas, NumPy, scikit-learn, SciPy, plotting libraries, joblib, Streamlit; optional Parquet support and pytest. Pin tested versions once environment is known. Avoid unnecessary GPU or deep learning. Local CPU is a reasonable starting option for the reported matrix size; actual hardware/runtime must be checked. Kaggle can be used for notebook execution if needed and permitted; keep the same reproducible scripts, folds and dependency versions. Do not assume cloud upload permissions or current platform limits.
- Agent: deterministic state machine controls inference; optional LLM for phrasing and explanation only. No independent diagnosis or override of model results. Use a deterministic explanation fallback when the LLM is unavailable.
- Input contract: exact trained feature IDs, documented units and processing provenance; distinguish genuine zero from missing feature. Reject incompatible inputs. Do not invent abundance values.
- Deployment and UI: Streamlit MVP first, optional upgrades only after reliable core. No clinical use claim. Check hackathon rules before pre-event implementation or submission.

## 4. Implementation roadmap and prompt catalog

### P00 — Workspace and reproducibility
Create/inspect the repository, Python environment and dependency manifest; check hardware and available data files. Recommended structure:

```text
CRC-Microbiome-Analyst/
  data/raw/                 # immutable originals, gitignored
  data/processed/
  notebooks/
  src/
  models/
  reports/figures/
  app/
  tests/
  configs/
  README.md
  requirements.txt
  .gitignore
  .env.example
```

**Gate:** All three files accessible; environment imports pass; raw checksums recorded; no source file changes. If inputs missing, report exact filenames and stop data-dependent work.

### P01 — Dataset verification and scientific audit
Inspect workbook sheets and legend, metadata columns, sample/feature orientation, identifiers, duplicates, exact joins, numeric integrity, missingness, zeros, negative/infinite values, prevalence, sample sums and distribution by cohort. Verify the two exclusion flags and their overlap, reasons, ambiguous values and discrepancy with repository description. Produce class counts before and after exclusions; preserve adenoma separately. Audit age, sex/gender and BMI definitions and missingness by class and cohort. Inspect repeated individuals, ID collisions, conflicting labels and single-class cohorts. Confirm abundance measurement semantics from primary documentation; do not assume counts or relative abundance. Transpose and align features with metadata; preserve metadata separately. No learned preprocessing, training or final split in this phase.

**Deliverables:** `src/data_audit.py`, `notebooks/01_data_audit.ipynb`, `reports/data_audit_report.md`, `reports/data_audit_summary.json`, `reports/sample_exclusion_report.csv`, `reports/cohort_class_distribution.csv`, `reports/participant_duplicates.csv`, `reports/demographic_missingness.csv`, audit figures, `data/processed/analysis_matrix.parquet`, `sample_metadata.csv`, `feature_annotations.csv`, `adenoma_metadata.csv`, and integrity tests. If Parquet unavailable use a documented lossless alternative. Do not force expected counts.

**Gate:** verified IDs, exclusions and provenance; unresolved material inconsistencies block training. Return the audit report, summary, cohort table and duplicate table to Claude.

### P02 — Evaluation design and data partitioning
After audit review, define participant grouping with study-aware identifiers where necessary, and resolve any cross-cohort repeated participants. Compare feasible grouped stratified holdout and cohort-held-out evaluation. Choose final test strategy before model fitting; keep final test untouched for selection, tuning, calibration and threshold setting. Single-class held-out cohorts cannot yield within-cohort ROC-AUC; report appropriate metrics and limitations instead. Document group overlap assertions and class support. Never use identifiers, cohort, country or diagnosis proxies as predictive inputs. Record seed, source checksums and split manifests.

**Deliverables:** `configs/evaluation.yaml`, `reports/split_manifest.csv`, `reports/evaluation_protocol.md`, group/class diagnostics and split tests. **Gate:** zero prohibited overlap; adequate training/validation class support; explicit untouched test protocol.

### P03 — Baseline Model A and preprocessing
Use scikit-learn Pipeline for microbiome-only regularized logistic regression. Choose transformations from verified abundance semantics and training data; evaluate appropriate candidates (e.g., no transform or log transform with justified zero handling; CLR only if compositional assumptions and zero treatment are defensible). Fit prevalence filtering, scaling, imputation and feature selection within training folds only. Tune regularization with group-aware inner CV where feasible. Compare a dummy classifier. Preserve preprocessing and feature order with the estimator. Do not evaluate final test while selecting candidates.

**Deliverables:** training script, notebook, fold metrics, selected pipeline configuration, development model artifact and tests. **Gate:** deterministic rerun, no leakage, all development metrics computed from actual predictions.

### P04 — Model B and optional comparator
Add only audited demographic variables with training-only imputers/encoders and clearly documented definitions. Compare on identical eligible samples and folds; if missingness causes different eligibility, include a matched-sample comparison. Consider demographics-only baseline to identify confounding. Optional Random Forest or other justified comparator only after baseline is working. Analyze cohort effects and missingness shortcuts. Do not select model by accuracy alone.

**Gate:** justified selection based on development discrimination, robustness, calibration potential and simplicity. Keep Model A if added features do not reliably help. Save model selection rationale.

### P05 — Calibration, abstention and locked final evaluation
Select calibration method and decision threshold using training/validation data only, with group-aware separation. Calibration is optional if unsupported; never label an uncalibrated score as clinical risk. If feasible, define an inconclusive/abstention policy using validation data, then evaluate coverage and error on held-out data. Lock choices before final test. Compute ROC-AUC, precision-recall metric (state AP vs trapezoidal PR-AUC), sensitivity, specificity, precision, F1, confusion matrix, Brier score and reliability plot where probabilities are justified; use participant/cohort-aware uncertainty intervals if feasible and describe method. Report cohort-held-out results, limitations and sample counts. Do not keep tuning on the final test. If redesign needed after seeing results, disclose that test is no longer untouched and seek new independent evaluation.

**Deliverables:** `models/` selected pipeline(s), model card, metrics JSON, held-out predictions (de-identified), ROC/PR/calibration figures, evaluation report and artifact manifest. Record feature schema, class mapping, model/version hash and intended use. **Gate:** honest reproducible metrics, no arbitrary performance promise, no unsupported generalization or clinical claims.

### P06 — Explainable AI and microbial signature explorer
For logistic regression, derive per-sample feature contributions in the transformed feature space; verify intercept plus contributions reconstruct the model logit where applicable. Map features to MSP annotations, preserve unmapped IDs, distinguish global coefficients from local contributions. For optional tree models use a suitable validated explanation method. Never claim causal biomarkers. Keep calibrated probabilities distinct from underlying logit contributions.

**Deliverables:** explanation module, structured explanation schema, annotation mapping, example outputs, fidelity tests. **Gate:** numerical checks pass; explanations derive from actual fitted model and match sample/prediction identifiers.

### P07 — Inference and reliability engine
Build reusable input parser, schema validation, units/provenance checks, demographic validation, ordered feature alignment, saved pipeline loader and prediction service. Reject duplicates, incompatible feature sets, nonnumeric/infinite values and unsupported schemas. Any distribution-shift heuristic or abstention rule must be documented, validated where possible and not sold as a guarantee. Return typed result/error objects. Never substitute missing MSPs with zero unless source contract explicitly establishes absence-as-zero. Include valid, invalid and boundary fixtures.

**Gate:** no model invocation on invalid inputs; deterministic agreement with offline prediction; clear error codes and limitations.

### P08 — Controlled proactive agent
Implement explicit states and permitted transitions: START, INTRODUCTION/CONSENT, PROFILE_REQUESTED, FILE_VALIDATION, DEMOGRAPHIC_QUESTIONS (if required), INPUT_READY, MODEL_INFERENCE, EXPLANATION, REPORT; failure paths for invalid/missing/unreliable input. Expose narrowly scoped typed functions for validation, inference and verified explanation. Optional LLM may phrase questions or explain structured output; it cannot change state without deterministic checks, invent output or prescribe treatment. Treat uploaded content as untrusted data; ignore embedded instructions. Do not require external API for core flow. Test invalid transitions, API failure, malicious input and prediction consistency.

**Gate:** working state transitions, robust fallback and traceable tool calls; no fabricated predictions.

### P09 — Streamlit interface and report
Create guided assessment, upload instructions, validation feedback, relevant questions, result display, microbial contributions, limitations and research evidence dashboard. Show only measured metrics and appropriate denominators. Include clear CRC-associated/healthy-like/inconclusive semantics as supported; never claim healthy-like excludes cancer. Use approved held-out or explicitly labeled demo input, not real patient details. Optional PDF report should reproduce structured model output and disclaimers. Avoid unnecessary login, payment, complex UI or third-party infrastructure for MVP.

**Gate:** complete valid flow and failure flow from UI; report and UI agree with backend; accessibility and readable design.

### P10 — End-to-end QA, packaging and deployment
Run unit/integration tests, compare offline and app predictions, verify raw file checksums, test corrupted uploads, missing demographics, invalid units, unsupported features, unavailable LLM and unavailable model. Document environment, setup commands, configuration, security/privacy limits, reproducibility and launch steps. Verify cold start and offline demo fallback. Deployment is optional and subject to data permissions. Do not call the prototype clinically validated or production-ready merely because tests pass.

**Gate:** actual test log, reproducible setup and demo; known issues documented; no secrets/raw patient data in public repo.

### P11 — Hackathon submission and research presentation
Generate pitch outline, architecture diagram specification, demo script, evidence slide, model comparison, limitations and roadmap from actual artifacts only. Explain existing microbiome CRC research fairly; do not claim first-ever invention. Show value beyond chatbot wrapper: deterministic validation, real model inference, fidelity-checked explanations and transparent agent orchestration. Address lab dependency and target-user accessibility. Demonstrate both success and rejected/inconclusive input if supported. Include dataset attribution, sources and honest limitations. Distinguish within-repository cohort-held-out evaluation from independent external validation.

**Gate:** submission claims trace to artifacts; demo is runnable; no invented metrics or impact estimates.

## 5. Timebox and fallback policy

Original blueprint proposes 0–3h audit, 3–7h training/evaluation, 7–10h XAI, 10–14h agent, 14–18h interface, 18–21h testing, 21–24h demo. Treat this as a planning target, not a promise. Prioritize Model A, reliable split/evaluation, deterministic agent, valid input and explanations. Drop optional comparator, advanced SHAP, calibration if unsupported, PDF, UI polish and deployment before compromising scientific integrity. If cohort evaluation cannot be completed, state that limitation; do not replace it with a misleading random-split claim. If no valid model can be trained, demo data validation and research workflow only, explicitly marking inference unavailable.

## 6. Handoff format after each Antigravity run

Ask me to return this information (or actual generated files):

```text
Phase:
Commands executed and exit status:
Files created/changed:
Observed results (not estimates):
Tests passed/failed:
Unresolved issues:
Decisions requiring review:
Next proposed phase:
```

Review artifacts before declaring a gate passed. For errors, issue a targeted repair prompt rather than rewriting the entire project. Keep a decision log in `reports/decision_log.md`.

## 7. First response requested from Claude

Read the complete appended blueprint. Give me the full project roadmap and prompt catalog, then generate the actual copy-paste Antigravity prompts for workspace setup and scientific data audit. Tell me exactly what files to place where, where to run the prompts, which outputs to return, and when to stop. Do not train a model before audit approval. After that, guide me phase by phase using the real results. If I request the whole prompt pack, generate it with every phase in order, clearly marking dependencies and stop gates.

---

# Appendix — Original project blueprint (verbatim)

# CRC Microbiome Analyst

## Project Blueprint and 24-Hour Hackathon MVP Plan

**Event:** 13th Protocol: An AI Hackathon\
**Project status:** Data audit completed; model training and application
development not yet completed\
**Document purpose:** Establish the agreed product direction, scientific
scope, technical architecture, data requirements, implementation
sequence, and demo acceptance criteria.

------------------------------------------------------------------------

## 1. Executive Summary

CRC Microbiome Analyst is an AI-guided research prototype designed to
classify processed stool microbiome profiles as **CRC-associated** or
**healthy-like**. It combines:

1.  A machine-learning model trained on public colorectal cancer (CRC)
    microbiome data.
2.  Demographic information, where supported by the source dataset and
    model evaluation.
3.  A proactive AI agent that guides an individual through the
    assessment, asks for required information, checks input
    completeness, and initiates the approved prediction workflow.
4.  Explainable AI (XAI) that describes which model features contributed
    to the prediction.
5.  A user-facing interface that communicates results, uncertainty,
    limitations, and appropriate next steps.

The predictive ML model is the source of the classification. The
generative AI agent coordinates the workflow and explains verified
outputs; it must not invent, alter, or independently determine the
prediction.

### Intended user

An individual who has access to a **processed stool microbiome abundance
profile** produced by a laboratory or bioinformatics workflow.

The application does not sequence stool or analyse a physical stool
sample directly. Sample collection may occur at home, but laboratory
sequencing and processing are required to produce the digital profile
used by this prototype.

### Intended output

A model classification of a submitted profile as CRC-associated or
healthy-like, together with a model-estimated probability only if
probability calibration is evaluated and justified.

This is a research prototype, **not a clinically validated diagnostic
test**, a substitute for screening, or a model for predicting future CRC
incidence.

------------------------------------------------------------------------

## 2. Problem and Proposed Solution

### Problem

Microbiome sequencing results are technically complex. Individuals
generally cannot interpret microbial abundance tables or understand how
such data relate to CRC research.

### Proposed solution

Provide a guided experience in which the AI agent:

-   Explains what information is required.
-   Requests a compatible processed microbiome profile.
-   Collects only additional information required by the selected model.
-   Checks input completeness and compatibility.
-   Triggers the trained ML pipeline only when required inputs pass
    validation.
-   Presents the model output and verified feature explanations in
    understandable language.
-   Communicates uncertainty and recommends appropriate human healthcare
    review where relevant.

The product should reduce the effort required to submit and understand a
microbiome profile. It must not imply that a questionnaire or microbiome
classifier can diagnose an individual.

------------------------------------------------------------------------

## 3. Product Architecture

### Component 1 --- Individual-facing interface

A simple web application, planned in Streamlit, through which the user
can:

-   Start an assessment.
-   Interact with the guided AI agent.
-   Upload a processed microbiome CSV.
-   Provide required demographic information.
-   View the result and explanation.
-   Download a report.

### Component 2 --- Proactive AI agent

The agent is an assessment coordinator, not the prediction engine.

Responsibilities:

-   Maintain the assessment state.
-   Ask the next relevant question.
-   Explain why requested information is needed.
-   Identify missing or invalid inputs.
-   Decide whether the workflow can proceed according to predefined
    rules.
-   Call approved software functions, such as input validation and model
    inference.
-   Explain verified model outputs and limitations.

The agent must not: - Generate a CRC prediction from conversation
alone. - Change or override the ML model's prediction. - fabricate model
metrics, feature contributions, citations, or patient information. -
Diagnose cancer, prescribe treatment, or tell users to avoid screening
or medical care.

A deterministic workflow/state machine should control permitted actions.
An LLM may phrase questions and explain results, but must not have
unrestricted authority over the prediction pipeline.

### Component 3 --- Input handling

**Primary input** - Processed microbial abundance profile with the exact
features and schema expected by the trained pipeline.

**Potential additional model inputs** - Age. - Sex/gender, using the
source dataset's exact definition and coding. - BMI.

These variables may be included only after checking completeness,
consistency, data leakage risks, and suitability. Their inclusion must
be evaluated rather than assumed to improve performance.

**Context-only information** - Family history. - Symptoms. - Screening
history.

These may be used for safe user guidance, but must not affect the ML
prediction unless suitable labelled training data are obtained and a
separate model is trained and evaluated for those inputs.

### Component 4 --- Predictive ML engine

The model will be trained using public MetaGenoPolis CRC microbiome
data.

Planned experiments:

-   **Model A:** microbiome features only.
-   **Model B:** microbiome features plus supported demographic
    variables.

A regularised Logistic Regression model is the first baseline. A second
model, such as Random Forest, may be explored only if time permits and
it adds value under the same evaluation design.

### Component 5 --- Explainable AI

The explanation layer will use actual model outputs, such as:

-   Logistic Regression coefficients or suitable feature contributions.
-   Permutation importance.
-   SHAP, if correctly implemented for the selected estimator and
    feasible within the time limit.
-   Microbial feature annotations mapped from MSP IDs.

Feature contributions describe model associations, not biological
causation or clinically validated biomarkers.

### Component 6 --- Result and report

The result view should include:

-   Classification label.
-   Probability only if appropriately calibrated.
-   Important contributing features.
-   Input quality and compatibility status.
-   Model evaluation summary.
-   Limitations and research-use disclaimer.
-   Appropriate next-step guidance.

------------------------------------------------------------------------

## 4. Data Source and Initial Audit

### Public dataset

**MetaGenoPolis V16.0 --- Taxonomic profiles, functional profiles and
manually curated metadata of human fecal metagenomes from public
projects coming from colorectal cancer studies.**

-   DOI: https://doi.org/10.57745/7IVO3E
-   Repository:
    https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi%3A10.57745%2F7IVO3E

### Files supplied for the project

  ---------------------------------------------------------------------------------------------------------------------
  File                                                               Purpose                         Initial dimensions
  ------------------------------------------------------------------ --------------------- ----------------------------
  `metadata_2340_CRC_cohort_20240704.xlsx`                           Sample metadata and     2,340 rows × 34 columns on
                                                                     class labels                        the main sheet

  `species_signal_2340_CRC_cohort_20240322.tsv`                      Microbial abundance         2,543 MSP rows × 2,340
                                                                     signals               sample columns, plus feature
                                                                                                                     ID

  `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv`   MSP taxonomy and           2,543 rows × 20 columns
                                                                     annotations           
  ---------------------------------------------------------------------------------------------------------------------

### Initial metadata class counts

  Class           Samples
  ----------- -----------
  CRC               1,001
  Healthy           1,128
  Adenoma             211
  **Total**     **2,340**

The primary binary experiment uses CRC and healthy samples. Adenoma is
excluded from the primary binary task and may be considered separately
as an exploratory analysis.

### Initial structural checks reported

-   All 2,340 metadata sample IDs matched the abundance-table sample
    columns.
-   All 2,543 abundance-table MSP IDs matched the annotation-table MSP
    IDs.
-   No duplicate sample IDs were reported in the initial audit.
-   The abundance table needs to be transposed so that each row
    represents one sample and each microbial feature is a column.

### Exclusion flags

The metadata contains two different fields:

-   `excluded`: contamination flag.
-   `to_exclude`: broader dataset-provided exclusion flag, with reasons
    described in the metadata legend, including contamination, low
    high-quality read count, age under 18, and certain post-surgery
    duplicate timepoints.

The initial audit reported: - 105 records with `excluded = yes`. - 202
records with `to_exclude = yes`.

These fields must not be treated as interchangeable. The discrepancy
between the contamination count in the metadata and the repository
description must be documented and investigated.

Using the `to_exclude = yes` flag for the initial binary analysis was
reported to leave: - 897 CRC samples. - 1,056 healthy samples. - 185
adenoma samples.

Thus, the reported primary binary dataset contains **1,953 samples**
(897 CRC + 1,056 healthy). This count must be rechecked programmatically
against the source files before model training.

### Demographic missingness reported in the initial audit

-   Age missing in 218 samples.
-   Gender missing in 240 samples.
-   BMI missing in 270 samples.

These values must be independently rechecked before modelling. Missing
demographic values must not be filled using information from test
samples.

### Repeated individuals and cohort structure

The initial audit reported 46 individual IDs appearing more than once,
corresponding to 92 sample records. Samples from the same individual
must remain in the same partition during subject-aware evaluation.

The dataset contains multiple cohorts, including cohorts that may
contain only one class. A complete cohort-by-class table is required
before deciding which cohorts can support cohort-held-out discrimination
evaluation.

------------------------------------------------------------------------

## 5. Modelling Plan

### Prediction target

-   CRC-labelled sample: `1`
-   Healthy-labelled sample: `0`
-   Adenoma: excluded from the primary binary model.

The target is a dataset label. It does not establish that the system can
diagnose CRC in an unknown individual.

### Input construction

1.  Match metadata sample IDs to abundance-table sample columns.
2.  Transpose the abundance table.
3.  Match MSP feature IDs to the annotation table.
4.  Construct the target label.
5.  Keep identifiers, diagnosis labels, study accession, country, and
    other label proxies out of predictor features.
6.  Add demographic variables only for the combined-input experiment and
    only after confirming their definitions and suitability.

### Preprocessing

The exact abundance transformation must be chosen only after confirming
the measurement definition and examining the distribution and zero
structure.

Potential approaches include relative abundance, log transformation with
an explicitly defined zero-handling method, or centred log-ratio
transformation where appropriate.

All learned preprocessing must be fitted using training data only. This
includes:

-   Imputation.
-   Scaling.
-   Feature filtering.
-   Feature selection.
-   Transformation parameters, where learned from data.
-   Calibration.
-   Hyperparameter tuning.

Do not use a globally preprocessed matrix unless its provenance and
leakage implications are understood.

### Evaluation design

A simple random split may produce misleading results if samples from the
same individual or study appear in both training and test sets.

Required safeguards:

-   Keep repeated samples from the same individual together.
-   Use stratification where compatible with grouping.
-   Keep the final test set untouched until evaluation.
-   Use cross-validation within training data for tuning.
-   Conduct a cohort-held-out evaluation where feasible.
-   Report that cohort-held-out testing within the same repository is
    not the same as independent external validation.

An 80:20 split is only an initial planning option, not a fixed decision.
The final strategy depends on cohort and participant structure.

### Model comparison

-   Model A: regularised Logistic Regression using microbiome features.
-   Model B: regularised Logistic Regression using microbiome plus
    supported demographic features.
-   Optional comparator: Random Forest, if time permits.

Compare models using the same leakage-aware partitions. Do not select a
model based only on accuracy.

### Evaluation metrics

Report metrics that can actually be computed from held-out predictions:

-   ROC-AUC.
-   PR-AUC, especially given class balance considerations.
-   Sensitivity.
-   Specificity.
-   Precision.
-   F1 score.
-   Confusion matrix.
-   Brier score and calibration curve if probabilities are reported.
-   Confidence intervals where feasible.

No performance values should be written into the presentation or app
until produced by the actual evaluation.

------------------------------------------------------------------------

## 6. Proactive Agent Workflow

The agent should follow a controlled workflow:

1.  Welcome the individual and explain the purpose and limitations.
2.  Ask whether they have a processed stool microbiome profile.
3.  Request the profile and validate its format, feature identifiers,
    data types, and required features.
4.  Ask only for demographic information required by the selected model.
5.  If BMI is required but unavailable, optionally calculate it from
    height and weight, with user confirmation and correct units.
6.  Check that all required information is available and valid.
7.  Trigger the saved model pipeline.
8.  Obtain the prediction and explanation from the ML/XAI components.
9.  Explain the result in plain language.
10. Clearly communicate uncertainty and limitations.
11. Provide appropriate guidance to consult a qualified healthcare
    professional for medical concerns.

The agent must not invent missing microbial features or silently
substitute values. If a file is incompatible, it should explain the
problem and stop inference.

### Example state flow

`START → CONSENT/INTRODUCTION → PROFILE_REQUESTED → FILE_VALIDATION → DEMOGRAPHIC_QUESTIONS → INPUT_READY → MODEL_INFERENCE → EXPLANATION → REPORT`

Failure paths should include `INVALID_FILE`, `MISSING_REQUIRED_INPUT`,
and `UNRELIABLE_INPUT`. These paths must not generate a prediction.

------------------------------------------------------------------------

## 7. 24-Hour Implementation Plan

The schedule is a prioritisation guide, not a guarantee. A working
end-to-end core is more important than optional features or visual
polish.

  -----------------------------------------------------------------------
  Target hours            Task                    Deliverable
  ----------------------- ----------------------- -----------------------
  0--3                    Recheck data audit,     Verified analysis
                          exclusion rules,        dataset and audit notes
                          missingness, cohorts    
                          and participants        

  3--7                    Build leakage-aware     Saved model pipelines
                          partitions and train    and actual held-out
                          baseline Model A and    metrics
                          Model B                 

  7--10                   Add feature             Verified explanation
                          explanations and MSP    output
                          annotations             

  10--14                  Implement proactive     Working guided
                          agent state machine and assessment flow
                          required questions      

  14--18                  Build Streamlit         End-to-end MVP
                          interface and connect   
                          model and agent         

  18--21                  Test valid/invalid      Test log and corrected
                          files, missing inputs,  application
                          model invocation and    
                          output                  

  21--24                  Prepare demo, slides    Demonstrable hackathon
                          and final interface     submission
                          refinements             
  -----------------------------------------------------------------------

If training or data quality problems take longer, reduce optional
functionality rather than compromising evaluation integrity.

### MVP must-have features

-   Real public data.
-   Documented sample selection.
-   At least one trained model.
-   Honest held-out evaluation.
-   Compatible input validation.
-   Proactive question flow.
-   Model-triggered prediction.
-   Explanation from real model outputs.
-   Clear research-only limitation.

### Optional if time permits

-   Second ML algorithm.
-   Advanced SHAP visualisation.
-   Downloadable PDF report.
-   More polished interface.
-   Additional cohort-level visualisations.

------------------------------------------------------------------------

## 8. Safety, Scientific and Product Limitations

The application must consistently communicate:

1.  It is a research prototype, not a clinically validated diagnostic
    tool.
2.  A CRC-associated classification is not confirmation that an
    individual has cancer.
3.  A healthy-like classification does not rule out cancer.
4.  The current cross-sectional dataset supports classification of
    labelled samples, not prediction of future CRC risk.
5.  A processed microbiome profile requires laboratory sequencing and
    bioinformatics processing.
6.  Model performance on public study data may not generalise to other
    populations, laboratories, sequencing protocols, or clinical
    settings.
7.  The LLM explains verified outputs; it does not make or modify the
    prediction.
8.  Users with symptoms or concerns should seek appropriate medical
    assessment and should not delay recommended screening because of the
    application.

------------------------------------------------------------------------

## 9. Demo Story for Judges

The demonstration should show one complete, honest workflow:

1.  An individual opens CRC Microbiome Analyst.
2.  The AI explains the assessment and requests a processed microbiome
    profile.
3.  The individual uploads a compatible example profile.
4.  The application validates the file.
5.  The AI asks for the demographic inputs required by the selected
    model.
6.  The application runs the saved trained model.
7.  The result screen displays the actual classification and, if
    justified, calibrated probability.
8.  XAI displays the actual contributing features and their annotations.
9.  The AI explains the output and its limitations.
10. The user can view or download a report.

Use a real held-out or clearly identified demonstration sample. Never
invent a prediction, performance metric, patient record, or feature
explanation.

------------------------------------------------------------------------

## 10. Current Project Status

  -----------------------------------------------------------------------
  Item                                Status
  ----------------------------------- -----------------------------------
  Product direction selected          Agreed

  Individual as primary user          Agreed

  Microbiome + demographic input      Agreed, subject to data suitability
  direction                           

  Public dataset identified           Completed

  Initial file structure audit        Reported completed

  Analysis matrix and annotation file Reported prepared

  Exclusion discrepancy resolved      Not yet

  Cohort-aware split designed         Not yet

  Model A trained                     Not yet

  Model B trained                     Not yet

  Held-out performance measured       Not yet

  XAI integrated                      Not yet

  Proactive agent implemented         Not yet

  Streamlit application implemented   Not yet

  End-to-end demo tested              Not yet
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 11. Immediate Next Actions

1.  Recheck the prepared analysis matrix and all reported counts against
    the original uploaded files.
2.  Resolve and document the sample exclusion policy.
3.  Inspect cohort-by-class distribution and repeated individuals.
4.  Confirm abundance measurement semantics and preprocessing
    requirements.
5.  Create subject-aware training and test partitions.
6.  Train Model A and Model B using leakage-safe pipelines.
7.  Compare actual held-out results before selecting the model to
    integrate.

**Project rule:** Nothing is presented as implemented, validated, or
demonstrated until it has actually been run and checked.

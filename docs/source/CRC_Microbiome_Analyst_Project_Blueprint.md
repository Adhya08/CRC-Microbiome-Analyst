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

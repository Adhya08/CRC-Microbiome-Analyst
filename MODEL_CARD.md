# Model Card — MODEL_CARD.md

**Document ID:** MOD-001  
**Project:** CRC Analyst  
**Model Name:** CRC Microbiome Classifier (Model A Baseline; Model B Optional)  
**Model Version:** 0.1.0-dev (Pre-training)  
**Status:** SPECIFICATION ONLY / METRICS NOT YET MEASURED  
**Last Updated:** 2026-11-28  

---

## 1. Model Overview and Intended Use

### 1.1 Intended Use
- **Primary Function:** Cross-sectional statistical classification of laboratory-processed human stool microbiome abundance profiles into two classes:
  - `1`: CRC-associated profile
  - `0`: Healthy-like profile
- **Intended User:** Computational biology researchers, bioinformaticians, and individuals with processed microbiome profiles seeking educational insights into microbial associations with colorectal cancer research.
- **Operating Context:** Experimental research prototype within an educational interface.

### 1.2 Prohibited and Out-of-Scope Uses
- **NOT A DIAGNOSTIC TOOL:** The model must never be used to diagnose colorectal cancer or colorectal adenomas.
- **NOT A SCREENING SUBSTITUTE:** The model must not replace or delay standard clinical screening protocols (e.g., colonoscopy, FIT).
- **NO FUTURE RISK PREDICTION:** The model does not estimate lifetime cancer risk, incidence, or progression.
- **NO TREATMENT GUIDANCE:** The model does not predict therapy response or suggest clinical interventions.
- **NO RAW SPECIMEN ANALYSIS:** The model cannot process physical stool samples; it operates exclusively on bioinformatics-derived MSP abundance profiles.

---

## 2. Planned Model Architecture and Baselines

### 2.1 Model A (Primary Baseline)
- **Feature Space:** Processed Metagenomic Species Pan-proteome (MSP) abundance signals (reported 2,543 features; final dimension verified in Prompt 02).
- **Algorithm:** Regularized Logistic Regression (scikit-learn `LogisticRegression`).
- **Regularization:** L2 (Ridge), L1 (Lasso), or ElasticNet tuned via group-aware inner cross-validation.
- **Preprocessing Pipeline:** Preprocessing steps (e.g., prevalence filtering, scaling, transformation) fitted strictly on training folds.

### 2.2 Model B (Multimodal Comparator — Contingent on Audit)
- **Feature Space:** Model A microbiome features plus audited demographic features (Age, Gender, BMI).
- **Inclusion Criteria:** Included only if demographic features show low missingness shortcut risk and demonstrate statistically significant out-of-fold performance gains over Model A.

### 2.3 Reference Baselines
- **Dummy Classifier:** Uniform stratified and most frequent class baselines evaluated on identical folds.
- **Optional Comparator:** Single tree-based ensemble (Random Forest) evaluated on identical splits if time permits.

---

## 3. Evaluation Metrics and Verification Status

> [!IMPORTANT]
> In accordance with Rule SCI-04, all performance metrics below are formally marked **NOT YET MEASURED**. Real numerical values will be populated strictly following locked test evaluation in Prompt 06.

| Metric | Target / Planned Metric | Actual Measured Value | Measurement Dataset |
| :--- | :--- | :--- | :--- |
| **ROC-AUC (Overall)** | Receiver Operating Characteristic AUC | *Not yet measured* | Locked Held-out Test Set |
| **Average Precision (AP)** | Area under Precision-Recall Curve | *Not yet measured* | Locked Held-out Test Set |
| **Sensitivity (Recall)** | True Positive Rate at locked threshold | *Not yet measured* | Locked Held-out Test Set |
| **Specificity** | True Negative Rate at locked threshold | *Not yet measured* | Locked Held-out Test Set |
| **Precision (PPV)** | Positive Predictive Value | *Not yet measured* | Locked Held-out Test Set |
| **F1 Score** | Harmonic mean of Precision and Recall | *Not yet measured* | Locked Held-out Test Set |
| **Brier Score** | Mean squared difference (calibration) | *Not yet measured* | Locked Held-out Test Set |
| **Cross-Cohort ROC-AUC** | Out-of-cohort generalization AUC | *Not yet measured* | Held-out Cohorts |

---

## 4. Evaluation Protocol and Anti-Leakage Safeguards

1. **Untouched Final Test Set:** A designated test partition will be frozen and isolated via `reports/test_lock.json`. Hyperparameters, feature selection, and decision thresholds will be locked in Stage A of Prompt 06 before test partition evaluation.
2. **Participant Grouping:** Samples from repeated individuals (reported 46 participants) will be grouped into the same partition (`group_id`) to prevent optimistic performance inflation.
3. **Probability Calibration:** Output scores will be labeled `UNCALIBRATED_SCORE` unless probability calibration (Platt scaling or isotonic regression) demonstrates verified improvement on independent development folds.
4. **Generalization Caveat:** Cohort-held-out validation within the MetaGenoPolis repository demonstrates cross-study robustness across public cohorts, but does not represent independent external clinical validation.

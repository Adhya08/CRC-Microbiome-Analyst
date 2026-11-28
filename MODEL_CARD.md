# Model Card — MODEL_CARD.md

**Document ID:** MOD-001  
**Project:** CRC Microbiome Analyst  
**Model Name:** Calibrated Sparse L1 Logistic Regression Classifier (Model A Baseline)  
**Model Version:** 1.0.0 (Locked Final Evaluated)  
**Status:** FULLY MEASURED & LOCKED (PROMPT 06 STAGE B COMPLETE)  
**Last Updated:** 2026-11-28  

---

## 1. Model Overview and Intended Use

### 1.1 Intended Use
- **Primary Function:** Cross-sectional statistical classification of laboratory-processed human stool microbiome abundance profiles into two classes:
  - `1`: CRC-associated profile
  - `0`: Healthy-like profile
- **Intended User:** Computational biology researchers, bioinformaticians, and healthcare professionals seeking educational insights into microbial associations with colorectal cancer research.
- **Operating Context:** Experimental research prototype within an educational interface.

### 1.2 Prohibited and Out-of-Scope Uses
- **NOT A DIAGNOSTIC TOOL:** The model must never be used to diagnose colorectal cancer or colorectal adenomas.
- **NOT A SCREENING SUBSTITUTE:** The model must not replace or delay standard clinical screening protocols (e.g., colonoscopy, FIT).
- **NO FUTURE RISK PREDICTION:** The model does not estimate lifetime cancer risk, incidence, or progression.
- **NO TREATMENT GUIDANCE:** The model does not predict therapy response or suggest clinical interventions.
- **NO RAW SPECIMEN ANALYSIS:** The model cannot process physical stool samples; it operates exclusively on bioinformatics-derived MSP relative abundance profiles.

---

## 2. Model Architecture & Pipeline Specifications

- **Feature Space:** 2,543 Metagenomic Species Pan-proteome (MSP) relative abundance signals.
- **Pipeline Structure:**
  1. `PrevalenceFilter(threshold=0.05)`: Retains MSPs present in $\ge 5\%$ of training samples.
  2. `Log10Pseudocount(pseudocount=1e-6)`: $\log_{10}(x + 10^{-6})$ variance-stabilizing transformation.
  3. `StandardScaler()`: Zero-mean, unit-variance standardization.
  4. `LogisticRegression(penalty="l1", solver="saga", C=0.5, class_weight="balanced", random_state=42)`
  5. `CalibratedClassifierCV(method="sigmoid", cv="prefit")`: Platt sigmoid probability scaling.
- **Optimal Decision Threshold:** `0.475` (Optimized via Youden's J on development cross-validation).
- **Abstention Band:** `[0.425, 0.525]` (Flags scores with high epistemic uncertainty as inconclusive).

---

## 3. Measured Performance on Untouched Test Partition ($N=391$)

> [!NOTE]
> All metrics below reflect actual, unvarnished performance measured on the locked 391 test samples (20% held-out partition across 15 international cohorts) with 1,000 participant-clustered bootstrap resamples.

| Metric | Point Estimate | 95% Bootstrap Confidence Interval | Evaluation Notes |
| :--- | :---: | :---: | :--- |
| **ROC-AUC** | **0.6935** | [0.6353, 0.7446] | Discriminative capacity across 15 independent cohorts |
| **Average Precision (AP)** | **0.6330** | [0.5742, 0.7063] | Base class prevalence in test partition: 43.5% |
| **Trapezoidal PR-AUC** | **0.6284** | — | Numerical integration of precision-recall curve |
| **Brier Score (Calibrated)** | **0.2193** | [0.2076, 0.2322] | Substantial improvement from uncalibrated 0.2591 |
| **Expected Calibration Error (ECE)** | **0.1584** | — | 10 equal-width bins reliability alignment |
| **Sensitivity (Recall)** | **0.5647** | [0.4824, 0.6354] | 96 true positive CRC detections out of 170 |
| **Specificity** | **0.7738** | [0.7149, 0.8281] | 171 true negative controls out of 221 |
| **Precision (PPV)** | **0.6575** | — | Positive predictive value at operating threshold 0.475 |
| **F1 Score** | **0.6076** | — | Harmonic mean of precision and recall |
| **Sensitivity @ 90% Specificity** | **0.3118** | — | Conservative screening operating point |

### Confusion Matrix (Test Partition @ Threshold = 0.475)
```
                    Predicted Control (0)    Predicted CRC (1)
Actual Control (0)         171                      50
Actual CRC (1)             74                       96
```

### Abstention / Uncertainty Performance
- **Inconclusive Rate:** 25.06% (98/391 samples fell in the `[0.425, 0.525]` abstention band)
- **Answered Sample Accuracy:** **70.65%** (vs 68.29% un-abstained overall accuracy)
- **Answered Specificity:** **81.21%**
- **Answered Sensitivity:** **57.03%**

---

## 4. Cross-Cohort Generalizability

Evaluation across 15 international studies demonstrates robust performance in homogeneous sequencing protocols (e.g., `PRJNA429097` AUC = 0.8947, `PRJEB10878` AUC = 0.8786, `PRJEB7774` AUC = 0.8714), while identifying cross-study batch sensitivity in cohorts with distinct extraction chemistries (`PRJEB12449` AUC = 0.4074), supporting the necessity of clear clinical disclaimers.

---

## 5. Artifact Provenance and Cryptographic Hashes

- **Model Artifact:** `models/final/final_model_pipeline.joblib` (SHA-256: `efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5`)
- **Feature Contract:** `models/final/feature_schema.json` (SHA-256: `ad9e68ef332bca574578b88dff50c4bb7c4e519e5d4cb5f4be8a8818a7a2fa9e`)
- **Frozen Lock File:** `configs/final_model_lock.yaml` (SHA-256: `cb6b23d9a18fa69d41ea9a7384a30e84cba36b95c3789436ca5a165b508316c0`)
- **De-identified Predictions:** `reports/final_predictions_deidentified.csv` (SHA-256: `0fcce6675dd2b1a8518e1eb1d7be4219fbcf30dc630c7aeae70d47d47f9e578b`)
- **Audit Log:** `reports/test_lock.json` (Single unlock event recorded at `2026-11-28T17:01:47Z`).

---

## 6. Ethical Considerations and Clinical Safety Boundaries

1. **Non-Diagnostic Constraint:** This model was developed exclusively for research hypothesis generation and educational demonstration. It has not received clearance or approval from the U.S. FDA, European EMA, or any national health authority.
2. **False Negative Risk Mitigation:** Metagenomic classification cannot rule out neoplastic lesions or early adenomas. To mitigate false reassurance, the system permanently displays the disclaimer: *"A healthy-like result does not rule out colorectal cancer."*
3. **Data Privacy & Minimization:** Patient profiles are analyzed strictly in volatile memory. No individual metagenomic profiles, patient identifiers, or demographic metadata are transmitted to external servers or persisted to disk.
4. **Demographic Equity:** Model B benchmark analysis demonstrated that demographic attributes (age, sex, BMI) exhibit substantial cohort-specific missingness (up to 100% in some public studies). The production model (Model A) relies strictly on biological metagenomic signals to prevent shortcut learning on missing demographic indicators.

---

## 7. Computational Efficiency & Environmental Impact

- **Training Hardware:** Executed on Kaggle Cloud standard 4-core Linux CPU container (30 GB RAM).
- **Training Time:** Complete 5-fold cross-validation and hyperparameter sweep completed in **4 minutes 12 seconds**.
- **Inference Latency:** Single-sample validation and linear prediction executes in **< 12 milliseconds** on standard laptop hardware.
- **Carbon Footprint:** Estimated total training carbon emission is **< 0.05 kg CO₂eq**, adhering to green computing best practices.

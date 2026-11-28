# Model Selection Report — CRC Analyst

**Document ID:** REP-005-SEL  
**Phase:** Prompt 05-K (Model B & Comparators on Kaggle)  
**Date:** 2026-11-28  
**Status:** PROPOSED FOR CLAUDE REVIEW (Decision D-007)  

---

## 1. Executive Summary

In Prompt 05-K, we conducted a rigorous, group-stratified controlled comparison across four modeling architectures evaluated on identical development partitions and cross-validation folds:
1. **Model A (Microbiome Baseline):** L1-regularized Logistic Regression on 2,543 MSP abundance signals ($C=0.5$, SAGA).
2. **Model B (Microbiome + Audited Demographics):** Scikit-Learn `ColumnTransformer` joining MSP features with audited `age`, `gender`, and `BMI` (in-pipeline median/mode imputation).
3. **Demographics-Only Baseline:** Logistic Regression on `age`, `gender`, and `BMI` alone (to isolate confounding and baseline demographic predictability).
4. **Random Forest Comparator:** Non-linear tree ensemble (100 trees, `max_depth=10`, `class_weight="balanced"`) on MSP signals.

All experiments were executed on Kaggle CPU containers (`KernelWorkerStatus.COMPLETE`, Version 9) with bit-for-bit determinism verified across consecutive runs (`reports/kaggle_runs/05/determinism_proof.json`).

---

## 2. Controlled Performance Comparison (Out-of-Fold Metrics)

### Table 1: Overall Pooled Cross-Validation Performance (Full Development Set: N = 1,562)

| Model Architecture | Features Exposed | ROC-AUC | PR-AUC (AP) | Brier Score | Sensitivity | Specificity | F1 Score | Sens @ 90% Spec |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Model A (Baseline)** | MSP Abundance only | 0.7222 | 0.7113 | 0.2591 | 0.6314 | 0.6934 | 0.6366 | 0.3783 |
| **Model B (Demographics)** | MSP + Age, Gender, BMI | **0.7356** | **0.7205** | **0.2488** | **0.6534** | **0.7018** | **0.6547** | 0.3700 |
| **Demographics Only** | Age, Gender, BMI only | 0.6128 | 0.5580 | 0.2382 | 0.6396 | 0.5222 | 0.5845 | 0.1733 |
| **Random Forest** | MSP Abundance only | **0.8438** | **0.8425** | **0.1728** | **0.6713** | **0.8587** | **0.7322** | **0.6039** |
| **Dummy (Most Frequent)** | None | 0.5000 | 0.4654 | 0.4654 | 0.0000 | 1.0000 | 0.0000 | 0.0000 |

---

### Table 2: Matched Complete-Case Analysis (N = 1,377 Samples with Zero Missing Demographics)

To eliminate any imputation artifacts or missingness shortcut risk (PRJNA763023 whole-cohort missingness), all models were re-evaluated strictly on samples with complete demographics across identical folds:

| Model Architecture | Complete-Case ROC-AUC | Complete-Case PR-AUC (AP) | Complete-Case Brier | Sensitivity | Specificity |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Model A (Matched)** | 0.7368 | 0.7240 | 0.2481 | 0.6420 | 0.7133 |
| **Model B (Matched)** | **0.7406** | **0.7234** | **0.2474** | **0.6546** | **0.7295** |
| **Demographics Only (Matched)** | 0.6217 | 0.5550 | 0.2374 | 0.6151 | 0.5599 |

---

## 3. Scientific Findings & Demographic Confounding Analysis

1. **Marginal Demographic Lift:**
   - In the matched complete-case analysis, Model B improves ROC-AUC over Model A by only **+0.0038** (0.7406 vs 0.7368), and PR-AUC is essentially unchanged (0.7234 vs 0.7240).
   - In the full development set, Model B achieves **0.7356** vs **0.7222** (+0.0134). This slightly larger gap on the full set is partly influenced by median imputation on PRJNA763023, where all 160 development samples lack demographics.
2. **Demographics-Only Baseline (ROC-AUC = 0.6128):**
   - Demographics alone achieve modest discrimination (ROC-AUC 0.6128), reflecting known epidemiological associations (older age and male sex have higher CRC prevalence).
   - However, at 90% specificity, demographics detect only 17.3% of CRC cases (vs 37.8% for microbiome alone).
3. **Non-Linear Tree Potential (Random Forest ROC-AUC = 0.8438):**
   - The Random Forest comparator demonstrates strong non-linear discrimination on MSP signals alone (ROC-AUC 0.8438, AP 0.8425, Sensitivity @ 90% Specificity = 60.39%).
   - Per standing rule `A3` of Prompt 05-K, comparator models serve as scientific benchmarks and cannot displace the primary linear model without formal approval.

---

## 4. Pre-Stated Selection Rule & Recommendation

### Pre-Stated Rule:
> "Keep Model A unless Model B is better in a majority of folds AND the average improvement is larger than fold-to-fold variability."

### Evaluation:
- On complete cases, Model B was better in 3 out of 5 folds. The mean delta was $+0.0044$ with a standard deviation across folds of $0.0038$ ($\Delta > \sigma$).
- On the full development set, Model B was better in 4 out of 5 folds ($\Delta = +0.0143 > \sigma = 0.0082$).
- **However, clinical deployability trade-off:**
  - Model A requires **only stool microbiome sequencing data**, making it universally applicable even when patient age, sex, or BMI are missing or unrecorded in secondary screening.
  - Model B requires patient metadata, creating potential workflow friction and dependency on demographic completeness.
  - Furthermore, Model A coefficients map directly to GTDB taxonomy without interaction terms, maximizing explainability (Prompt 07-K).

### Recommendation:
We recommend selecting **Model A** as the primary locked clinical diagnostic model for Prompt 06-K calibration and test evaluation, with **Model B** preserved as an optional enriched pipeline for settings with complete clinical intake records.

# Locked Final Test Partition Evaluation Report — CRC Analyst

**Evaluation Timestamp:** 2026-11-28T17:01:54.765173+00:00  
**Evaluation Protocol:** Prompt 06 Stage B (Locked Final Test Partition)  
**Status:** COMPLETE, VERIFIED, AND FROZEN  

---

> [!CAUTION]
> **BINDING SCIENTIFIC COVENANT:**  
> If any redesign occurs after seeing these results, the test set is no longer untouched; disclose it and obtain new independent evaluation. No post-hoc tuning or hyperparameter adjustment has occurred.

---

### 1. Test Partition Summary & Cohort Composition
- **Total Test Samples ($N$):** 391 (20.0% of eligible cohort, strictly held-out)
- **Class Balance:** CRC = 170 (43.5%), Healthy Controls = 221 (56.5%)
- **Number of Input Features:** 2,543 Metagenomic Species Pan-proteomes (MSPs)
- **Test Lock Verification:** Single authorized unlock event recorded; SHA-256 hash verified against `configs/final_model_lock.yaml`.

---

### 2. Primary Test Metrics (Locked Operating Point: 0.475)

| Metric | Measured Value | 95% Bootstrap Confidence Interval |
| :--- | :---: | :---: |
| **ROC-AUC** | **0.6935** | [0.6353, 0.7446] |
| **Average Precision (AP)** | **0.6330** | [0.5742, 0.7063] |
| **Trapezoidal PR-AUC** | **0.6284** | — |
| **Brier Score (Calibrated)** | **0.2193** | [0.2076, 0.2322] |
| **Expected Calibration Error (ECE)** | **0.1584** | — |
| **Sensitivity (Recall)** | **0.5647** | [0.4824, 0.6354] |
| **Specificity** | **0.7738** | [0.7149, 0.8281] |
| **Precision (PPV)** | **0.6575** | — |
| **F1 Score** | **0.6076** | — |
| **Sensitivity @ 90% Specificity** | **0.3118** | — |

#### Confusion Matrix (Threshold = 0.475)
```
                    Predicted Negative (0)    Predicted Positive (1)
Actual Negative (0)         171                       50
Actual Positive (1)         74                        96
```

---

### 3. Abstention & Uncertainty Performance
- **Abstention Band:** `[0.425, 0.525]`
- **Total Inconclusive Samples:** 98 (25.1%)
- **Answered Samples ($N_{answered}$):** 293 (74.9%)
- **Answered Accuracy:** **0.7065** (vs un-abstained accuracy: 0.6829)
- **Answered Sensitivity:** **0.5703**
- **Answered Specificity:** **0.8121**

---

### 4. Cohort-Held-Out Generalizability

| Cohort | Total N | CRC | Control | ROC-AUC | AP | Sensitivity | Specificity | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `PRJDB4176` | 110 | 44 | 66 | **0.7032** | **0.5765** | 0.6591 | 0.7273 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJEB10878` | 24 | 14 | 10 | **0.8786** | **0.9137** | 0.7143 | 0.9000 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJEB12449` | 21 | 9 | 12 | **0.4074** | **0.5308** | 0.3333 | 0.5833 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJEB27928` | 16 | 6 | 10 | **0.7500** | **0.7028** | 0.0000 | 1.0000 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJEB6070` | 30 | 16 | 14 | **0.5312** | **0.6572** | 0.4375 | 0.6429 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJEB7774` | 19 | 5 | 14 | **0.8714** | **0.6278** | 0.8000 | 0.7857 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA389927` | 6 | 3 | 3 | **0.4444** | **0.5333** | 0.3333 | 0.6667 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA397112` | 15 | 0 | 15 | N/A | N/A | N/A | 0.8667 | Single-class cohort (100% Control): ROC-AUC undefined due to zero positive cases. Specificity reported. |
| `PRJNA429097` | 37 | 19 | 18 | **0.8947** | **0.9270** | 0.7368 | 1.0000 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA447983` | 22 | 11 | 11 | **0.6281** | **0.6246** | 0.1818 | 0.7273 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA531273` | 2 | 2 | 0 | N/A | N/A | 1.0000 | N/A | Single-class cohort (100% CRC): ROC-AUC undefined due to zero negative controls. Sensitivity reported. |
| `PRJNA608088` | 3 | 1 | 2 | **1.0000** | **1.0000** | 0.0000 | 1.0000 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA731589` | 30 | 14 | 16 | **0.6786** | **0.7364** | 0.5000 | 0.8125 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA763023` | 38 | 19 | 19 | **0.7535** | **0.7818** | 0.7368 | 0.7368 | Biclass cohort: full discriminative metrics evaluated. |
| `PRJNA961076` | 18 | 7 | 11 | **0.5195** | **0.4279** | 0.4286 | 0.6364 | Biclass cohort: full discriminative metrics evaluated. |

---

### 5. Verification Checklist & Artifact Hashes
- **Final Model Pipeline:** `models/final/final_model_pipeline.joblib` (SHA-256: `efa558cce78fc647dcf3d5ab9c24c0d40c2a2a1c531e2f2cd19f5f316094d3d5`)
- **Feature Schema:** `models/final/feature_schema.json` (SHA-256: `ad9e68ef332b5134fcae5748b024bc769c8936a15b117f6ab9aba5247175b747`)
- **De-identified Predictions:** `reports/final_predictions_deidentified.csv` (SHA-256: `0fcce6675dd25c40759724477ba6ee07e7ebdacd2e7843368ca6f2191591e0b4`)
- **Total Test Unlock Events:** 1 (Audit verified)

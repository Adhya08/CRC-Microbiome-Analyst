# CRC Analyst — Evaluation Protocol & Cross-Validation Strategy

**Document ID:** REP-EVAL-001  
**Status:** PROPOSED (Pending Claude Review Gate — Decision D-006)  
**Author:** Antigravity Autonomous Agent  
**Date:** 2026-11-28  
**Prerequisites:** Prompt 02 Accepted (Decision D-005; User `AUDIT ACCEPTED` recorded 2026-11-28; `cohort_class_distribution.csv` verified)  

---

## 1. Executive Summary & Protocol Principles

This document defines the formal participant grouping, partitioning architecture, evaluation metrics, and validation strategy for the CRC Analyst machine learning pipeline. In strict compliance with `RULES.md`, `ARCHITECTURE.md`, and `docs/source/CRC_Analyst_Kaggle_Addendum.md`, **no model fitting or hyperparameter tuning has been performed** prior to the approval of this protocol.

### Core Evaluation Directives:
1. **Zero Information Leakage:** Participant identities, technical batch identifiers, and geography must never leak between training, validation, and test partitions.
2. **Untouched Test Partition:** A dedicated ~20% test partition (391 samples) is physically separated and software-locked via `reports/test_lock.json`. It will remain untouched until Prompt 06 Stage B.
3. **Group-Aware Stratification:** All samples from the same participant are strictly quarantined to a single fold.
4. **Honest Metric Reporting:** Single-class cohorts are explicitly barred from ROC-AUC computation; class-imbalanced cohorts report precision-recall AUC (PR-AUC) and Brier scores alongside ROC-AUC.
5. **Clear External Validation Boundary:** Leave-one-cohort-out evaluation across studies within the curated MetaGenoPolis dataset demonstrates cross-study robustness, but does **not** constitute independent prospective external validation.

---

## 2. Primary Binary Eligible Cohort

Following the accepted exclusion policy (`D-005`), the primary binary classification cohort is defined as follows:

| Population Category | Total Samples in Raw Matrix | Exclusion Reason | Primary Binary Eligible Set |
| :--- | :--- | :--- | :--- |
| **Colorectal Cancer (CRC)** | 913 | 16 longitudinal t2 / low quality | **897** |
| **Healthy Controls** | 1,068 | 12 longitudinal t2 / low quality | **1,056** |
| **Adenoma** | 359 | Excluded from primary binary task (D-005) | **0** |
| **Total Cohort Size** | **2,340** | **387 Excluded** | **1,953** |

### Participant Grouping Verification (`group_id`):
- **Rule:** `group_id = f"{study_accession}_{individual_id}"` (sanitized string representation).
- **Group Uniqueness:** In the primary eligible binary set (1,953 samples), every sample corresponds to a distinct participant.
- **Cross-Cohort Collision Audit:** Cross-referencing `individual_id` across different `study_accession` values confirmed zero collisions. Total unique groups: **1,953**.

---

## 3. Analysis of Open Design Questions (Kaggle Addendum A2)

### A2(i): Cohort Unit Selection for Cohort-Held-Out Evaluation

We evaluated three potential granularities for defining a "cohort" unit:
1. **Option 1: Study Accession (15 units):** Standard NCBI/EBI accession (`PRJDB4176`, `PRJEB6070`, etc.).
   - *Advantage:* Represents the physical sequencing project and wet-lab batch.
   - *Limitation:* `PRJEB6070` (Zeller 2014) contains two distinct national cohorts (Germany: 40 eligible; France: 112 eligible); `PRJNA389927` (Hannigan 2018) contains USA (27 eligible) and Canada (3 eligible).
2. **Option 2: Study Accession $\times$ Country Subcohort (17 units):** Identifies geographic sub-populations within projects (`PRJEB6070_DEU`, `PRJEB6070_FRA`, `PRJNA389927_USA`, `PRJNA389927_CAN`).
   - *Advantage:* Captures both technical sequencing batch and host population dietary/genetic background.
   - *Limitation:* Splitting creates tiny subcohorts (e.g. `PRJNA389927_CAN` with only 1 CRC and 2 Healthy samples).
3. **Option 3: Workbook Study Name (17 units):** References publication citations (`ZellerG_2014`, `YuJ_2017`, etc.).
   - *Limitation:* Exactly matches Study Accession except for naming style.

> [!NOTE]
> **Recommendation (PROPOSED):** Use **Study Accession (15 units)** as the primary cross-study evaluation unit to test generalization across wet-lab sequencing centers, while reporting subcohort breakdown (`Study Accession x Country`) in diagnostics.

---

### A2(ii): Analysis of Single-Class India Cohorts (`PRJNA397112` and `PRJNA531273`)

The data audit revealed two cohorts from India with absolute single-class enrollment:
- **`PRJNA397112` (DhakanDB_2019, IND):** 74 Eligible Healthy Controls, **0 CRC**.
- **`PRJNA531273` (GuptaA_2019, IND):** 11 Eligible CRC Cases, **0 Healthy Controls**.

#### The Confounding Trap of "Holding Out India":
If an evaluation were to hold out the country "India" as a combined test set:
$$\text{Class}(s) = \begin{cases} 1 (\text{CRC}) & \text{if } s \in \text{PRJNA531273 (Gupta)} \\ 0 (\text{Healthy}) & \text{if } s \in \text{PRJNA397112 (Dhakan)} \end{cases}$$
The target disease label is **100% collinear with the sequencing center batch effect** ($r = 1.00$). Any machine learning classifier that simply detects sequencing library preparation differences, read-length artifacts, or lab-specific reagents between Dhakan and Gupta would achieve an artificial **AUC = 1.00**, while learning zero biological cancer signal.

#### Proposed Options for Single-Class Cohorts:

| Option | Treatment in Training | Evaluation Metric | Methodological Trade-off |
| :--- | :--- | :--- | :--- |
| **Option A (Complete Exclusion)** | Excluded from training entirely | Not evaluated | Prevents batch contamination, but discards 74 Indian healthy controls and 11 Indian CRC profiles, reducing non-Western representation. |
| **Option B (Stratified Inclusion + Class-Specific Holdout)** | Included in Development pool | `PRJNA397112`: Specificity only ($N=74$)<br>`PRJNA531273`: Sensitivity only ($N=11$) | Maximizes geographic diversity. Forbids combined India ROC-AUC; reports honest one-sided operating points. |
| **Option C (Train on Western only, Test on India)** | Excluded from training | Specificity on Dhakan; Sensitivity on Gupta | Stringent zero-shot transfer test, but sacrifices training sample size. |

> [!IMPORTANT]
> **Recommendation (PROPOSED):** Adopt **Option B**.
> 1. Retain both cohorts in the development cross-validation pool to allow algorithms to learn microbiome diversity from non-Western populations.
> 2. **Strictly forbid calculating ROC-AUC or PR-AUC** on either cohort individually or combined as "India".
> 3. Report **Specificity only** (and False Positive Rate) for `PRJNA397112` ($N=74$), and **Sensitivity only** (and False Negative Rate) for `PRJNA531273` ($N=11$).

---

### A2(iii): Handling Cohorts with Severe Class Imbalance

Several multi-class cohorts exhibit extreme class imbalance:
- **`PRJEB6070_DEU` (Zeller Germany):** 35 CRC vs. 5 Healthy (87.5% CRC). A single false positive changes the False Positive Rate by 20 percentage points ($1/5 = 0.20$).
- **`PRJEB27928_DEU` (Wirbel Germany):** 21 CRC vs. 58 Healthy (73.4% Healthy).
- **`PRJNA389927_CAN` (Hannigan Canada):** 1 CRC vs. 2 Healthy.

#### Evaluation Safeguards:
1. **Minimum Class Support Threshold:** Any cohort or validation slice evaluated with ROC-AUC must contain at least **10 samples per class**. Slices with $<10$ samples in either class (such as `PRJNA389927_CAN`) are excluded from per-cohort ROC-AUC reporting and evaluated only within aggregated partitions.
2. **Dual Metric Reporting:** In addition to ROC-AUC (which is sensitive to false positive rates in small negative classes), we mandate reporting:
   - **Average Precision (PR-AUC):** Directly measures precision across recall levels under prevalence shifts.
   - **Brier Score:** Assesses absolute probability calibration.
   - **Operating Point Sensitivities:** Sensitivity at 90% fixed specificity, and Specificity at 90% fixed sensitivity.

---

## 4. Primary Partitioning Architecture: Stratified Group Holdout & CV

To ensure robust model comparison and calibration without data leakage, the 1,953 eligible samples are partitioned using a two-stage hierarchical design:

```mermaid
flowchart TD
    Total["Primary Eligible Cohort (1,953 Samples: 897 CRC, 1,056 Healthy)"]
    Total -->|Deterministic Stratified Group Split 80:20 (Seed 42)| Dev["Development Partition (80% ~ 1,562 Samples)<br>718 CRC, 844 Healthy"]
    Total -->|Deterministic Stratified Group Split 80:20 (Seed 42)| Test["Locked Final Test Partition (20% ~ 391 Samples)<br>179 CRC, 212 Healthy<br>LOCKED via reports/test_lock.json"]
    
    Dev --> Fold0["CV Fold 0 (~312 Samples)"]
    Dev --> Fold1["CV Fold 1 (~312 Samples)"]
    Dev --> Fold2["CV Fold 2 (~312 Samples)"]
    Dev --> Fold3["CV Fold 3 (~312 Samples)"]
    Dev --> Fold4["CV Fold 4 (~312 Samples)"]
```

### Partition Allocations:
- **Development Partition (80%):**
  - **Total Samples:** 1,562
  - **CRC Cases:** 718 (45.97%)
  - **Healthy Controls:** 844 (54.03%)
  - **Purpose:** 5-fold cross-validation for feature selection, model comparison (Prompt 04, 05), hyperparameter tuning, and probability calibration (Prompt 06 Stage A).
- **Final Test Partition (20%):**
  - **Total Samples:** 391
  - **CRC Cases:** 179 (45.78%)
  - **Healthy Controls:** 212 (54.22%)
  - **Status:** **STRICTLY LOCKED** in `reports/test_lock.json`. No development training bundle or feature loader may access these samples prior to Prompt 06 Stage B.

### 5-Fold Cross-Validation Breakdown (Development):
Each inner fold in development maintains balanced class support:
- Fold 0: ~144 CRC, ~169 Healthy
- Fold 1: ~144 CRC, ~169 Healthy
- Fold 2: ~143 CRC, ~169 Healthy
- Fold 3: ~143 CRC, ~168 Healthy
- Fold 4: ~144 CRC, ~169 Healthy

---

## 5. Secondary Benchmark: Multi-Class Leave-One-Cohort-Out (LOCO)

For secondary evaluation of cross-study generalizability, the 11 multi-class cohorts with adequate support ($\ge 10$ CRC and $\ge 10$ Healthy) will serve as rotating test sets:
1. `PRJDB4176` (YashidaS_2019, JPN)
2. `PRJEB10878` (YuJ_2017, CHN)
3. `PRJEB12449` (VogtmannE_2016, USA)
4. `PRJEB27928` (WirbelJ_2019, DEU)
5. `PRJEB6070` (ZellerG_2014, DEU/FRA)
6. `PRJEB7774` (FengQ_2015, AUT)
7. `PRJNA429097` (YangJ_2020, CHN)
8. `PRJNA447983` (ThomasAM_2019, ITA)
9. `PRJNA731589` (LiuN_2022, CHN)
10. `PRJNA763023` (YangY_2021, CHN)
11. `PRJNA961076` (GrionBAR_2024, BRA)

### Critical Scope Limitation:
Cohort-held-out validation within this dataset demonstrates model stability across distinct clinical centers and geographies present in MetaGenoPolis V16.0. However, because all samples underwent harmonized bioinformatic processing and taxonomic assignment through the MGP pipeline, **this does not replace true independent prospective clinical validation**.

---

## 6. Software Test Lock Specifications

The final test set is governed by `src/crc_analyst/splits/test_lock.py` and `reports/test_lock.json`:
- `is_test_locked()` defaults to `True`.
- `load_development_data()` strictly asserts that `partition != 'test'`, raising a `PermissionError` if any test row is detected.
- `load_test_data()` requires an explicit `reason` string ($\ge 10$ characters) and records an immutable timestamped audit entry before unlocking.
- Development packages for Kaggle (`package_for_kaggle.py --mode dev-data`) physically exclude all 391 test rows.

---

## 7. Claude Review Gate Checklist

Before advancing to Prompt 04-K, the following items are submitted for formal review:
- [x] Composite participant grouping rule (`study_accession + "_" + individual_id`) verified with zero collisions.
- [x] Primary binary eligible cohort count verified at exactly 1,953 samples (897 CRC, 1,056 Healthy).
- [x] Mathematical confounding of combined India holdout demonstrated ($r=1.00$).
- [x] One-sided metric reporting for single-class cohorts established (Specificity for Dhakan, Sensitivity for Gupta).
- [x] Primary 80:20 stratified holdout + 5-fold group CV architecture specified.
- [x] Test lock mechanism and physical packaging quarantine operational.
- [x] Limitation on cross-cohort generalization formally documented.

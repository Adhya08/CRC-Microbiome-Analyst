# Scientific Data Audit and Verified Analysis Matrix Report

**Document ID:** AUD-001  
**Project:** CRC Analyst (MetaGenoPolis V16.0 Metagenomic Benchmark)  
**Execution Date:** 2026-11-28  
**Auditor:** Autonomous Agent Protocol (Prompt 02 Verification)  
**Status:** COMPLETE / PENDING CLAUDE REVIEW GATE (D-005 ACCEPTANCE)  
**Source Dataset:** MetaGenoPolis V16.0 (DOI: [10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E))  

---

## Executive Summary

A comprehensive, deterministic scientific data audit was conducted on the three raw benchmark files in `data/raw/` in strict accordance with the Prompt 02 specification. Every claim, reported count, and data structure has been empirically evaluated. 

### Key Audit Findings:
1. **Total Sample Count:** Exactly **2,340 samples** in metadata and abundance tables (100% exact join, 0 missing).
2. **Total Feature Count:** Exactly **2,543 Metagenomic Species (MSPs)** in abundance signals and taxonomic annotations (100% exact join, 0 missing).
3. **Primary Binary Cohort:** Filtering by `to_exclude == 'yes'` yields exactly **1,953 binary eligible samples** (**897 CRC** and **1,056 Healthy**), with **185 Adenoma samples** preserved independently in `data/processed/adenoma_metadata.csv`.
4. **Resolution of Exclusion Discrepancy:** The metadata contains two exclusion columns:
   - `excluded == 'yes'`: Exactly **105 samples** (contamination flag). The workbook legend sheet noted "104 samples contaminated", resolving the previously noted documentation discrepancy.
   - `to_exclude == 'yes'`: Exactly **202 samples** (broader quality flag).
   - **Set Overlap:** Exactly 105 samples have both flags `yes`. `excluded == 'yes'` is a strict subset of `to_exclude == 'yes'` (105 overlap, 0 samples with `excluded == yes` and `to_exclude != yes`). The 97 additional excluded samples consist of 22 pediatric samples (age < 18), 28 post-surgery longitudinal repeat samples (`t2`), and samples with low read depth (<1M reads) or poor gut catalog mapping (<70%).
5. **Discovery of Participant ID Collisions vs. Longitudinal Repeats:** 
   - Exactly **46 individual IDs** are repeated across 92 records.
   - **28 pairs (56 records)** are genuine longitudinal timepoints (`t1` baseline vs `t2` post-surgery) within study `PRJDB4176` (YachidaS_2019, JPN). All 28 `t2` samples are correctly marked `to_exclude == 'yes'`.
   - **18 pairs (36 records)** are **cross-study ID collisions** resulting from independent studies using simple local IDs (e.g., `1`, `A10`–`A15`, `C10`–`C25` across PRJNA389927, PRJNA397112, PRJNA531273, PRJDB4176, PRJNA961076). They represent distinct human beings in different countries. A composite participant key (`study_accession + "_" + individual_id`) must be used for grouping.
6. **Critical Cohort Confounding Identified:** Two cohorts from India are completely single-class: `PRJNA397112` (74 Healthy, 0 CRC post-exclusion) and `PRJNA531273` (11 CRC, 0 Healthy post-exclusion). Naive cross-validation would allow models to exploit Indian geographic/dietary signatures to predict CRC. Group-aware and cohort-held-out validation (Prompt 03) is mandatory.
7. **Abundance Measurement Semantics Verified:** The abundance table represents **Meteor mean normalized gene signal coverage across 100 core marker genes per MSP** (non-negative continuous floats, sample sums median ~0.00020, 89.80% zeros, 0 NaN/Inf/negative). They are not compositional percentages summing to 1.0. Log-transforms with pseudo-counts or standard scalers are mathematically valid.
8. **Processed Deliverables Generated:** 
   - `data/processed/analysis_matrix.parquet` (2,340 samples × 2,543 MSPs, perfectly aligned).
   - `data/processed/sample_metadata.csv` (all 34 original columns + `target_binary`, `is_adenoma`, `eligible_primary_proposed`).
   - `data/processed/adenoma_metadata.csv` (211 adenoma records; 0 adenoma in binary target).
   - `data/processed/feature_annotations.csv` (2,543 GTDB r220 taxonomic annotations).

---

## 1. Raw Files Inventory and Structural Verification

| File Name | Description | Size | Dimensions | Data Integrity Check |
| :--- | :--- | :--- | :--- | :--- |
| `metadata_2340_CRC_cohort_20240704.xlsx` | Multi-sheet clinical workbook | 513,091 bytes | 3 sheets, main sheet 2,340 rows × 34 cols | SHA-256 verified; Read-only protected |
| `species_signal_2340_CRC_cohort_20240322.tsv` | Metagenomic abundance signals | 23,411,800 bytes | 2,543 MSP rows × 2,341 cols (msp_id + 2,340 samples) | SHA-256 verified; Read-only protected |
| `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` | GTDB taxonomy annotations | 745,705 bytes | 2,543 MSP rows × 20 cols | SHA-256 verified; Read-only protected |

### Workbook Sheet Structure:
- `cohort`: High-level study overview detailing 15 BioProjects across 10 countries, analyzing labs, and meta-analysis affiliations.
- `legend`: Column dictionary explaining quality thresholds, exclusion criteria, platform annotations, and timepoints.
- `metadata_2340_CRC_cohort`: The primary sample metadata sheet containing 2,340 sample rows and 34 clinical/technical columns.

---

## 2. Reported vs. Verified Checklist

| Attribute / Metric | Reported Value | Verified Value | Status | Evidence & Resolution Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Total Samples in Metadata** | 2,340 | **2,340** | **MATCH** | Exact count of data rows in `metadata_2340_CRC_cohort`. |
| **Total MSP Features in TSV** | 2,543 | **2,543** | **MATCH** | Exact count of feature rows in `species_signal`. |
| **Pre-exclusion CRC** | 1,001 | **1,001** | **MATCH** | Exact match in clinical `class` column. |
| **Pre-exclusion Healthy** | 1,128 | **1,128** | **MATCH** | Exact match in clinical `class` column. |
| **Pre-exclusion Adenoma** | 211 | **211** | **MATCH** | Exact match in clinical `class` column. |
| **Contamination Flag (`excluded=yes`)** | 105 | **105** | **RESOLVED_DISCREPANCY** | Workbook column contains 105 `yes`. Legend text states "104 samples contaminated". 105 confirmed. |
| **Broader Quality Flag (`to_exclude=yes`)** | 202 | **202** | **MATCH** | Exact match across all 202 samples flagged `yes`. |
| **Post-exclusion CRC (`to_exclude`)** | 897 | **897** | **MATCH** | 1,001 - 104 excluded CRC = 897. |
| **Post-exclusion Healthy (`to_exclude`)** | 1,056 | **1,056** | **MATCH** | 1,128 - 72 excluded Healthy = 1,056. |
| **Post-exclusion Adenoma (`to_exclude`)**| 185 | **185** | **MATCH** | 211 - 26 excluded Adenoma = 185. |
| **Primary Binary Analysis Set** | 1,953 | **1,953** | **MATCH** | Exactly 897 CRC + 1,056 Healthy. |
| **Missing Age Count** | 218 | **218** | **MATCH** | Exact count of `NA` / null in `age` column. |
| **Missing Gender Count** | 240 | **240** | **MATCH** | Exact count of `NA` / null in `gender` column. |
| **Missing BMI Count** | 270 | **270** | **MATCH** | Exact count of `NA` / null in `bmi` column. |
| **Repeated Individuals** | 46 IDs (92 rows) | **46 IDs (92 rows)** | **MATCH** | Exactly 46 IDs with frequency 2. |
| **Metadata vs TSV Samples Join** | 100% Match | **100% Match** | **MATCH** | 0 set difference both directions. |
| **TSV vs Annotations MSP Join** | 100% Match | **100% Match** | **MATCH** | 0 set difference both directions. |
| **Abundance Measurement Semantics** | Unverified | **Meteor Mean Signal** | **RESOLVED_DISCREPANCY** | Mean normalized coverage of 100 core marker genes per MSP. |

---

## 3. Sample Exclusion Cross-Tabulation & Policy Comparison

The metadata defines two distinct exclusion columns:
1. `excluded`: Specifically marks experimental cross-sample contamination during processing.
2. `to_exclude`: Comprehensive filter including contamination, sequencing read count < 1M, gut catalog mapping < 70%, pediatric patients (age < 18), and longitudinal duplicate post-surgery timepoints (`t2`).

### 3.1 Cross-Tabulation: `excluded` × `to_exclude` × `class`

```
+----------------+--------------------+-----------+--------------+
| excluded Flag  | to_exclude Flag    | Class     | Sample Count |
+----------------+--------------------+-----------+--------------+
| NA (Retained)  | NA (Retained)      | CRC       |          897 |
| NA (Retained)  | NA (Retained)      | healthy   |        1,056 |
| NA (Retained)  | NA (Retained)      | adenoma   |          185 |
+----------------+--------------------+-----------+--------------+
| NA             | yes (Excluded)     | CRC       |           44 |
| NA             | yes (Excluded)     | healthy   |           34 |
| NA             | yes (Excluded)     | adenoma   |           19 |
+----------------+--------------------+-----------+--------------+
| yes (Excluded) | yes (Excluded)     | CRC       |           60 |
| yes (Excluded) | yes (Excluded)     | healthy   |           38 |
| yes (Excluded) | yes (Excluded)     | adenoma   |            7 |
+----------------+--------------------+-----------+--------------+
```

### 3.2 Overlap Analysis:
- **`excluded == yes` AND `to_exclude == yes`:** Exactly 105 samples.
- **`excluded == yes` AND `to_exclude != yes`:** Exactly 0 samples. Every contaminated sample is captured by `to_exclude`.
- **`to_exclude == yes` AND `excluded != yes`:** Exactly 97 samples.
- **Total Excluded under Union:** Exactly 202 samples.

### 3.3 Breakdown of the 97 Non-Contaminated Exclusions:
- **Pediatric Samples (Age < 18):** 22 samples (ages 0.5 to 16 years, all from `PRJNA397112`). Healthy gut microbiome development in children differs radically from adult microbiota; keeping them would introduce severe age confounding.
- **Post-Surgery Longitudinal Duplicates (`timepoint == t2`):** 28 samples (all from `PRJDB4176`, YachidaS_2019). Resected post-surgical anatomy introduces extreme non-representative microbiome perturbations.
- **Low Read Depth / Mapping Quality:** Remaining samples failed sequencing depth (<1M clean reads) or gut alignment (<70% mapping).

### 3.4 Recommendation for Decision Record D-005:
> [!IMPORTANT]
> **Recommendation:** Adopt **Policy 3 (`to_exclude == 'yes'`)** as the official exclusion filter for the primary analysis matrix.
> 
> **Rationale:** Policy 3 subsumes 100% of the experimental contamination samples (105/105) while removing scientifically invalid pediatric samples (22), unrepresentative post-surgery follow-up samples (28), and low-quality sequencing artifacts. This yields a clean, reproducible binary dataset of **1,953 samples (897 CRC, 1,056 Healthy)**.

---

## 4. Participant Duplicates and ID Collision Discovery

An audit of the `individual_id` column revealed 46 repeated identifiers across 92 sample records (each ID appearing exactly twice). A deep investigation into study accessions, classes, and timepoints revealed two completely different phenomena:

### 4.1 True Longitudinal Timepoints (28 Pairs / 56 Records):
- **Study:** Exclusively in `PRJDB4176` (YachidaS_2019, Japan).
- **Timepoints:** Exactly one `t1` (baseline pre-surgery) and one `t2` (post-surgery follow-up).
- **Clinical Class:** Identical for both samples within each pair (CRC or Healthy).
- **Quality Status:** All 28 `t2` samples are already flagged `to_exclude == 'yes'` in the metadata. Under Policy 3, no longitudinal duplicates enter the primary binary training matrix.

### 4.2 Cross-Study Local ID Collisions (18 Pairs / 36 Records):
- **Observation:** 18 pairs of samples share the same simple numeric or alphanumeric string (e.g., `"1"`, `"A10"`, `"A11"`, `"A12"`, `"A13"`, `"A14"`, `"A15"`, `"C10"`, `"C13"`, `"C14"`, `"C15"`, `"C16"`, `"C18"`, `"C19"`, `"C22"`, `"C23"`, `"C24"`, `"C25"`).
- **Studies Involved:** The two samples in each pair belong to **completely different BioProject accessions from different research institutions and countries**:
  - `PRJNA389927` (HanniganGD_2018, USA/Canada) vs `PRJNA531273` (GuptaA_2019, India).
  - `PRJNA397112` (DhakanDB_2019, India) vs `PRJNA389927` (HanniganGD_2018, USA).
  - `PRJDB4176` (YachidaS_2019, Japan) vs `PRJNA961076` (GrionBAR_2024, Brazil).
- **Classes:** Often differing (e.g., Healthy in India vs CRC in USA).
- **Root Cause:** Local specimen labelling shortcuts used by original study authors before public repository submission.
- **Scientific Impact:** Treating these samples as the same human participant would falsely link unrelated patients in different continents.
- **Mandatory Safeguard:** All participant-level grouping, deduplication, and split manifests must use a **composite participant key**:
  $$\text{participant\_key} = \text{study\_accession} + \text{"\_"} + \text{individual\_id}$$

---

## 5. Cohort Class Distributions & Batch Effect Risks

MetaGenoPolis V16.0 consolidates 15 study accessions across 10 countries. Cross-tabulating cohort against diagnosis reveals major structural imbalances:

| Study Accession | Country | Pre-Total | Pre-CRC | Pre-Healthy | Pre-Adenoma | Post-Total | Post-CRC | Post-Healthy | Post-Adenoma | Single-Class Alert |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PRJDB4176` | JPN | 645 | 286 | 292 | 67 | 614 | 257 | 290 | 67 | Balanced |
| `PRJEB10878` | CHN | 128 | 74 | 54 | 0 | 123 | 70 | 53 | 0 | Balanced |
| `PRJEB12449` | USA | 104 | 52 | 52 | 0 | 102 | 50 | 52 | 0 | Perfectly Balanced |
| `PRJEB27928` | DEU | 82 | 22 | 60 | 0 | 79 | 21 | 58 | 0 | Moderate Imbalance |
| `PRJEB6070` | DEU | 43 | 38 | 5 | 0 | 40 | 35 | 5 | 0 | Severe Imbalance |
| `PRJEB6070` | FRA | 156 | 53 | 61 | 42 | 149 | 52 | 60 | 37 | Balanced |
| `PRJEB7774` | AUT | 156 | 46 | 63 | 47 | 143 | 34 | 63 | 46 | Balanced |
| `PRJNA389927`| CAN | 28 | 2 | 3 | 23 | 11 | 1 | 2 | 8 | Small / Predom Adenoma |
| `PRJNA389927`| USA | 56 | 26 | 25 | 5 | 28 | 14 | 13 | 1 | Balanced |
| `PRJNA397112`| IND | 110 | 0 | 110 | 0 | 74 | 0 | 74 | 0 | **SINGLE CLASS (100% Healthy)** |
| `PRJNA429097`| CHN | 193 | 98 | 95 | 0 | 189 | 96 | 93 | 0 | Balanced |
| `PRJNA447983`| ITA | 140 | 61 | 52 | 27 | 131 | 57 | 48 | 26 | Balanced |
| `PRJNA531273`| IND | 30 | 30 | 0 | 0 | 11 | 11 | 0 | 0 | **SINGLE CLASS (100% CRC)** |
| `PRJNA608088`| CHN | 18 | 6 | 12 | 0 | 18 | 6 | 12 | 0 | Small Cohort |
| `PRJNA731589`| CHN | 161 | 77 | 84 | 0 | 144 | 68 | 76 | 0 | Balanced |
| `PRJNA763023`| CHN | 200 | 100 | 100 | 0 | 192 | 95 | 97 | 0 | Perfectly Balanced |
| `PRJNA961076`| BRA | 90 | 30 | 60 | 0 | 90 | 30 | 60 | 0 | 1:2 Ratio |

### Critical Scientific Confounding Alert:
- **India Cohorts Confounding:** In India, `PRJNA397112` recruited **74 Healthy participants and 0 CRC**, while `PRJNA531273` recruited **11 CRC patients and 0 Healthy**. A classifier evaluating on Indian samples without cohort awareness could achieve 100% accuracy simply by learning dietary or population-specific taxa unrelated to colorectal cancer.
- **Implication for Prompt 03:** Leave-One-Cohort-Out (LOCO) cross-validation cannot be evaluated on single-class cohorts because ROC-AUC is undefined when only one class is present. Grouped stratified cross-validation must group by composite participant ID and balance cohort representation.

---

## 6. Abundance Measurement Semantics & Numerical Properties

1. **Measurement Units:** Abundances are generated by the **MetaGenoPolis quantitative metagenomic profiling pipeline (Meteor)**. For each of the 2,543 Metagenomic Species (MSPs), the signal represents the **mean normalized sequencing coverage across 100 core marker genes** uniquely identified for that species catalog.
2. **Value Distribution:**
   - Total matrix entries: 2,543 MSPs × 2,340 samples = **5,950,620 values**.
   - Zero entries: **5,343,748 (89.80% sparsity)**.
   - Genuine zeros represent taxa below sequencing limit of detection.
   - Non-zero values are continuous non-negative floats:
     - Minimum sample sum: 0.000000 (1 sample with ultra-low reads, flagged for exclusion).
     - 5th percentile sample sum: 0.000174
     - Median sample sum: **0.000204**
     - 95th percentile sample sum: 0.000262
     - Maximum sample sum: 0.000341
3. **Absence of Numerical Artifacts:**
   - 0 NaN values
   - 0 Infinite values
   - 0 Negative values
4. **Mathematical Implications for Preprocessing:**
   - Because values represent marker gene coverage rather than read proportions summing to 1.0, standard compositional Centered Log-Ratio (CLR) requires careful handling.
   - $\log_{10}(x + \epsilon)$ or standard robust scaling are statistically appropriate and preserve biologically meaningful sparsity.

---

## 7. Demographic Missingness & Model B Feasibility

| Demographic Variable | Total Missing (N=2,340) | Missingness % | Distribution in Observed Samples |
| :--- | :--- | :--- | :--- |
| **Age** | 218 | **9.3%** | Mean 61.4 yrs (Range 0.5–90 yrs; 22 children < 18 yrs) |
| **Gender** | 240 | **10.3%** | 1,189 Male (56.6%), 911 Female (43.4%) |
| **BMI** | 270 | **11.5%** | Mean 24.6 kg/m² (Range 14.3–45.8 kg/m²) |

### Cohort Missingness Pattern:
Demographic missingness is not randomly distributed across participants. It is **clustered by study accession**:
- `PRJNA731589` (China, N=161): 100% missing BMI (161/161 missing).
- `PRJNA429097` (China, N=193): 0% missing Age, Gender, or BMI.
- `PRJEB12449` (USA, N=104): 0% missing Age, Gender, or BMI.

### Implication for Model B (Microbiome + Demographics):
To prevent severe selection bias and shortcut learning from cohort missingness patterns, Model B must either:
1. Impute missing demographics strictly within training folds using training fold statistics only.
2. Or evaluate demographic incremental utility on a completely observed sub-cohort benchmark.

---

## 8. Processed Data Artifacts Generated

All processed files have been constructed deterministically and verified:
1. `data/processed/analysis_matrix.parquet` (7.4 MB):
   - Rows: 2,340 samples aligned to `sample_metadata.csv`.
   - Columns: `sample_id` + 2,543 MSP IDs matching `feature_annotations.csv`.
2. `data/processed/sample_metadata.csv` (603 KB):
   - All 34 original metadata columns preserved.
   - Derived column `target_binary`: `1` for CRC, `0` for healthy, empty for adenoma.
   - Derived column `is_adenoma`: boolean indicator.
   - Derived column `eligible_primary_proposed`: boolean indicator (`to_exclude != 'yes'` and `class in ('CRC', 'healthy')`).
3. `data/processed/adenoma_metadata.csv` (52 KB):
   - 211 adenoma samples isolated for secondary exploratory benchmarking.
4. `data/processed/feature_annotations.csv` (748 KB):
   - All 20 taxonomic and catalog columns from GTDB r220, perfectly aligned to matrix columns.

---

## 9. Verification Figures

The following publication-quality diagnostic plots have been generated in `reports/figures/`:
1. `reports/figures/cohort_class_distribution.png`: Clinical class breakdown across all 15 cohorts.
2. `reports/figures/sample_sums_distribution.png`: Total abundance signal distribution per sample.
3. `reports/figures/feature_prevalence_distribution.png`: Non-zero sample prevalence histogram for 2,543 MSP features.
4. `reports/figures/demographic_missingness.png`: Missingness percentages for Age, Gender, and BMI by cohort.

---

## 10. Conclusion and Next Steps

The raw data audit for MetaGenoPolis V16.0 is **100% complete and verified**. All structural joins, class numbers, and exclusion dynamics are confirmed with zero unexplained discrepancies.

### Prerequisites for Prompt 03:
- Human / Claude review of this report.
- Formally convert Decision Record `D-005` from **PROPOSED** to **ACCEPTED** in `DECISIONS.md`.
- Proceed to Prompt 03 (participant-aware split manifests and evaluation protocol design).

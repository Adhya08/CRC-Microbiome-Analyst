# Scientific Data Audit and Verified Analysis Matrix Report

**Document ID:** AUD-001  
**Project:** CRC Analyst (MetaGenoPolis V16.0 Metagenomic Benchmark)  
**Execution Date:** 2026-11-28 (Updated Prompt 02-R1)  
**Auditor:** Autonomous Agent Protocol  
**Status:** COMPLETE / AMENDED (P02-R1 TARGETED CORRECTIONS)  
**Source Dataset:** MetaGenoPolis V16.0 (DOI: [10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E))  

---

## Executive Summary

A comprehensive, deterministic scientific data audit was conducted on the three raw benchmark files in `data/raw/` in strict accordance with the Prompt 02 and Prompt 02-R1 specifications. All reported numbers, sample counts, percentiles, and distributions are derived programmatically from `reports/data_audit_summary.json` and the companion CSV reports.

### Key Audit Findings:
1. **Total Sample Count:** Exactly **2,340 samples** in metadata and abundance tables (100% exact join, 0 diff).
2. **Total Feature Count:** Exactly **2,543 Metagenomic Species (MSPs)** in abundance signals and taxonomic annotations (100% exact join, 0 diff).
3. **Primary Binary Cohort:** Filtering by `to_exclude == 'yes'` yields exactly **1,953 binary eligible samples** (**897 CRC** and **1,056 Healthy**), with **185 Adenoma samples** preserved independently in `data/processed/adenoma_metadata.csv`.
4. **Resolution of 104 vs 105 Contamination Figure (`DOCUMENTED_NONMATERIAL`):**
   - In raw workbook `metadata_2340_CRC_cohort_20240704.xlsx`, sheet `'legend'`, Cell `C9` states verbatim:
     > `"104 samples contaminated (experimental contamination between samples during sample processing)"`
   - In the primary metadata sheet `metadata_2340_CRC_cohort`, column `excluded` contains exactly **105 samples** flagged `"yes"`.
   - The 1-sample difference represents an unexplained curation note discrepancy in the raw Excel workbook legend.
   - **Non-Materiality:** This difference does not alter the primary analysis cohort under `D-005` because all 105 contaminated samples are 100% subsumed within `to_exclude == 'yes'` (105/105).
5. **Exact Mutually Exclusive Breakdown of Exclusions (202 Total):**
   - Total samples with `to_exclude == 'yes'`: **202**.
   - Samples excluded for more than one reason: **8 samples** (3 Contamination + Pediatric; 5 Contamination + Low QC).
   - Mutually Exclusive Disjoint Groups:
     * Only Contamination: **97**
     * Only Pediatric (< 18 yrs): **19**
     * Only Post-Surgery (`t2` longitudinal duplicate): **28**
     * Only Low QC (read count < 1M or gut mapping < 70%): **50**
     * Contamination + Pediatric: **3**
     * Contamination + Low QC: **5**
     * **Total Accounted For:** 202 (exact match with 202).
   - The **97 non-contaminated exclusions** consist of exactly 19 pediatric-only, 28 post-surgery-only, and 50 low-QC-only samples.
6. **Longitudinal Timepoints vs. Cross-Study ID Collisions:**
   - Exactly **46 individual IDs** appear more than once (total **92 sample records**, each appearing exactly twice).
   - **28 pairs (56 records)** are genuine longitudinal timepoints (`t1` baseline vs `t2` post-surgery) in study `PRJDB4176` (YachidaS_2019, JPN). **All 28 pairs are 100% CRC patients** (none are healthy). All 28 `t2` samples have `to_exclude == 'yes'` and are excluded.
   - **18 pairs (36 records)** are cross-study local ID collisions (`1`, `A10`–`A15`, `C10`–`C25`) across independent BioProjects in different countries.
   - **Mandatory Participant Key:** Composite string `study_accession + "_" + individual_id` is 100% unique across all 2,340 samples, except for the 28 longitudinal pairs.
7. **Cohort Granularity and Indian Cohorts Confounding Alert:**
   - Evaluated at both study-level (15 `study_accession`s) and subcohort-level (17 `study_accession + "_" + country` groups).
   - In India, `PRJNA397112_IND` is **100% Healthy** (74 samples post-exclusion) and `PRJNA531273_IND` is **100% CRC** (11 samples post-exclusion).
8. **Abundance Signal Semantics and Zero-Sum Verification:**
   - All 2,340 samples: Min = 0.000000000, p05 = 0.000168869, Median = 0.000224836, p95 = 0.000277432, Max = 0.000341801.
   - Eligible 1,953 samples: Min = 0.000067580, p05 = 0.000170375, Median = 0.000224286, p95 = 0.000275979, Max = 0.000341801.
   - Smallest non-zero feature value: **0.000000000318** ($3.18 \times 10^{-10}$).
   - Zero-sum sample: Exactly 1 sample (`SRS2267553`, PRJNA389927, Adenoma). It is flagged `to_exclude == 'yes'` and is strictly NOT in the eligible set.

---

## 1. Raw Files Inventory and Structural Verification

| File Name | Purpose | Size | Dimensions | Checksum Status |
| :--- | :--- | :--- | :--- | :--- |
| `metadata_2340_CRC_cohort_20240704.xlsx` | Sample metadata, clinical classes, exclusion flags | 513,091 bytes | 3 sheets, main sheet 2,340 rows × 34 cols | VERIFIED (SHA-256 match, read-only) |
| `species_signal_2340_CRC_cohort_20240322.tsv` | Metagenomic abundance signals | 23,411,800 bytes | 2,543 MSP rows × 2,341 cols (msp_id + 2,340 samples) | VERIFIED (SHA-256 match, read-only) |
| `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` | GTDB taxonomy annotations for MSPs | 745,705 bytes | 2,543 MSP rows × 20 cols | VERIFIED (SHA-256 match, read-only) |

---

## 2. Reported vs. Verified Checklist

| Attribute / Metric | Reported Value | Verified Value | Status | Resolution Notes |
| :--- | :--- | :--- | :--- | :--- |
| Total Samples in Metadata | 2,340 | **2,340** | MATCH | Exact match across all metadata rows. |
| Total MSP Feature Rows in TSV | 2,543 | **2,543** | MATCH | Exact match across all TSV rows. |
| Pre-exclusion CRC Samples | 1,001 | **1,001** | MATCH | Exact match in clinical class column. |
| Pre-exclusion Healthy Samples | 1,128 | **1,128** | MATCH | Exact match in clinical class column. |
| Pre-exclusion Adenoma Samples | 211 | **211** | MATCH | Exact match in clinical class column. |
| Contamination Flag (`excluded=yes`) | 105 | **105** | DOCUMENTED_NONMATERIAL | Legend Cell C9 states "104 samples contaminated"; column contains 105. All 105 are in to_exclude. |
| Broader Quality Flag (`to_exclude=yes`) | 202 | **202** | MATCH | Exact match across all 202 samples flagged yes. |
| Post-exclusion CRC (`to_exclude`) | 897 | **897** | MATCH | 1,001 - 104 excluded CRC = 897. |
| Post-exclusion Healthy (`to_exclude`) | 1,056 | **1,056** | MATCH | 1,128 - 72 excluded Healthy = 1,056. |
| Post-exclusion Adenoma (`to_exclude`) | 185 | **185** | MATCH | 211 - 26 excluded Adenoma = 185 (isolated in adenoma_metadata.csv). |
| Primary Binary Analysis Dataset | 1,953 | **1,953** | MATCH | Exact match: 897 CRC + 1,056 Healthy. |
| Missing Age Count | 218 | **218** | MATCH | Exact count of NA/null in age column. |
| Missing Gender Count | 240 | **240** | MATCH | Exact count of NA/null in gender column. |
| Missing BMI Count | 270 | **270** | MATCH | Exact count of NA/null in bmi column. |
| Repeated Individual IDs | 46 (92 records) | **46 (92 records)** | MATCH | 28 longitudinal pairs (PRJDB4176), 18 cross-study collisions. |
| Exact ID Join: Metadata vs TSV Columns | 100% Match | **100% Match (0 diff)** | MATCH | All 2,340 samples exist in both files. |
| Exact ID Join: TSV Rows vs MSP Annotations | 100% Match | **100% Match (0 diff)** | MATCH | All 2,543 MSP IDs exist in both files. |

---

## 3. Cohort Granularity and Distribution

To support robust splitting decisions in Prompt 03, the distribution of samples across diagnosis is evaluated at two granularities:
1. **Study Accession Level (`study_accession`):** 15 public BioProjects.
2. **Subcohort Level (`subcohort_key = study_accession + "_" + country`):** 17 distinct international subcohorts, reflecting multinational studies such as PRJEB6070 (ZellerG_2014, Germany vs France) and PRJNA389927 (HanniganGD_2018, USA vs Canada).

| Subcohort Key | Study Accession | Study Paper Name | Country | Pre-Total | Pre-CRC | Pre-H | Pre-Aden | Post-Total | Post-CRC | Post-H | Post-Aden | Post Balance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PRJDB4176_JPN` | `PRJDB4176` | YashidaS_2019 | JPN | 645 | 286 | 292 | 67 | 614 | 257 | 290 | 67 | Balanced |
| `PRJEB10878_CHN` | `PRJEB10878` | YuJ_2017 | CHN | 128 | 74 | 54 | 0 | 123 | 70 | 53 | 0 | Balanced |
| `PRJEB12449_USA` | `PRJEB12449` | VogtmannE_2016 | USA | 104 | 52 | 52 | 0 | 102 | 50 | 52 | 0 | Balanced |
| `PRJEB27928_DEU` | `PRJEB27928` | WirbelJ_2019 | DEU | 82 | 22 | 60 | 0 | 79 | 21 | 58 | 0 | Balanced |
| `PRJEB6070_DEU` | `PRJEB6070` | ZellerG_2014 | DEU | 43 | 38 | 5 | 0 | 40 | 35 | 5 | 0 | Balanced |
| `PRJEB6070_FRA` | `PRJEB6070` | ZellerG_2014 | FRA | 156 | 53 | 61 | 42 | 149 | 52 | 60 | 37 | Balanced |
| `PRJEB7774_AUT` | `PRJEB7774` | FengQ_2015 | AUT | 156 | 46 | 63 | 47 | 143 | 34 | 63 | 46 | Balanced |
| `PRJNA389927_CAN` | `PRJNA389927` | HanniganGD_2018 | CAN | 28 | 2 | 3 | 23 | 11 | 1 | 2 | 8 | Balanced |
| `PRJNA389927_USA` | `PRJNA389927` | HanniganGD_2018 | USA | 56 | 26 | 25 | 5 | 28 | 14 | 13 | 1 | Balanced |
| `PRJNA397112_IND` | `PRJNA397112` | DhakanDB_2019 | IND | 110 | 0 | 110 | 0 | 74 | 0 | 74 | 0 | [SINGLE CLASS] |
| `PRJNA429097_CHN` | `PRJNA429097` | YangJ_2020 | CHN | 193 | 98 | 95 | 0 | 189 | 96 | 93 | 0 | Balanced |
| `PRJNA447983_ITA` | `PRJNA447983` | ThomasAM_2019 | ITA | 140 | 61 | 52 | 27 | 131 | 57 | 48 | 26 | Balanced |
| `PRJNA531273_IND` | `PRJNA531273` | GuptaA_2019 | IND | 30 | 30 | 0 | 0 | 11 | 11 | 0 | 0 | [SINGLE CLASS] |
| `PRJNA608088_CHN` | `PRJNA608088` | ChangH_2021 | CHN | 18 | 6 | 12 | 0 | 18 | 6 | 12 | 0 | Balanced |
| `PRJNA731589_CHN` | `PRJNA731589` | LiuN_2022 | CHN | 161 | 77 | 84 | 0 | 144 | 68 | 76 | 0 | Balanced |
| `PRJNA763023_CHN` | `PRJNA763023` | YangY_2021 | CHN | 200 | 100 | 100 | 0 | 192 | 95 | 97 | 0 | Balanced |
| `PRJNA961076_BRA` | `PRJNA961076` | GrionBAR_2024 | BRA | 90 | 30 | 60 | 0 | 90 | 30 | 60 | 0 | Balanced |

### Cohort Confounding Findings:
- **India Cohorts Confounding:** In India, `PRJNA397112_IND` recruited **74 Healthy participants and 0 CRC**, while `PRJNA531273_IND` recruited **11 CRC patients and 0 Healthy**. A classifier evaluating on Indian samples without cohort awareness could achieve high accuracy simply by learning dietary or population-specific taxa unrelated to colorectal cancer.
- **Single-Class Alert:** Splitting protocols in Prompt 03 cannot evaluate Leave-One-Cohort-Out (LOCO) ROC-AUC on `PRJNA397112_IND` or `PRJNA531273_IND` alone because ROC-AUC is mathematically undefined for single-class evaluation sets.

---

## 4. Exclusion Reasons and Overlap Breakdown

The metadata defines two distinct exclusion columns:
1. `excluded`: Specifically marks experimental cross-sample contamination during processing.
2. `to_exclude`: Comprehensive filter including contamination, sequencing read count < 1M, gut catalog mapping < 70%, pediatric patients (age < 18), and longitudinal duplicate post-surgery timepoints (`t2`).

### 4.1 Cohort Drops Explained:
- **Why `PRJNA531273_IND` drops from 30 to 11:** 19 samples excluded (17 contaminated, 2 low read depth < 5M).
- **Why `PRJNA397112_IND` drops from 110 to 74:** 36 samples excluded (14 contaminated only, 19 pediatric only < 18 yrs, 3 both contaminated and pediatric).

### 4.2 Exclusion Reasons by Cohort Table:
The exact sample counts per cohort and reason are exported to `reports/exclusion_reason_by_cohort.csv`.

---

## 5. Demographic Missingness Patterns

Demographic missingness is not randomly distributed across participants. It is **clustered by study accession**:

| Study Accession | Country | Total Samples | Missing Age (%) | Missing Gender (%) | Missing BMI (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PRJDB4176` | JPN | 645 | 0 (0.0%) | 0 (0.0%) | 1 (0.2%) |
| `PRJEB10878` | CHN | 128 | 0 (0.0%) | 0 (0.0%) | 1 (0.8%) |
| `PRJEB12449` | USA | 104 | 0 (0.0%) | 0 (0.0%) | 3 (2.9%) |
| `PRJEB27928` | DEU | 82 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| `PRJEB6070` | DEU | 199 | 0 (0.0%) | 0 (0.0%) | 5 (2.5%) |
| `PRJEB7774` | AUT | 156 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| `PRJNA389927` | USA | 84 | 0 (0.0%) | 0 (0.0%) | 1 (1.2%) |
| `PRJNA397112` | IND | 110 | 0 (0.0%) | 0 (0.0%) | 3 (2.7%) |
| `PRJNA429097` | CHN | 193 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| `PRJNA447983` | ITA | 140 | 0 (0.0%) | 27 (19.3%) | 32 (22.9%) |
| `PRJNA531273` | IND | 30 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| `PRJNA608088` | CHN | 18 | 18 (100.0%) | 12 (66.7%) | 18 (100.0%) |
| `PRJNA731589` | CHN | 161 | 0 (0.0%) | 1 (0.6%) | 0 (0.0%) |
| `PRJNA763023` | CHN | 200 | 200 (100.0%) | 200 (100.0%) | 200 (100.0%) |
| `PRJNA961076` | BRA | 90 | 0 (0.0%) | 0 (0.0%) | 6 (6.7%) |

### Critical Clinical Narrative Correction:
- The cohorts with 100% missing demographics are **`PRJNA763023_CHN`** (100% missing Age, Gender, and BMI) and **`PRJNA608088_CHN`** (100% missing Age and BMI; 66.7% missing Gender).
- `PRJNA447983_ITA` has 19.3% missing Gender and 22.9% missing BMI.
- `PRJNA731589_CHN` has 0% missing Age, 0.6% missing Gender, and 0% missing BMI.
- **Scientific Safeguard:** Whole-cohort missingness functions as a cohort-identifying shortcut. Imputing missing values within folds does not solve cross-cohort missingness shortcuts. Evaluation of Model B eligibility (microbiome + demographics) is strictly deferred to Prompt 05.

---

## 6. Abundance Measurement Semantics & Numerical Properties

### 6.1 Documentation Evidence and Sub-Claim Verification:
- **Documentation Sources:**
  * Raw workbook `metadata_2340_CRC_cohort_20240704.xlsx`, sheet `'legend'`, Cell `C7`: `"MGS: number of species detected"` and Cell `C5`: `"gut_mapped_read_count / gut_mapped_pc: number of mapped reads and percentage onto gut catalogue"`.
  * Recherche Data Gouv repository (DOI: `10.57745/7IVO3E`), file: `species_signal_2340_CRC_cohort_20240322.tsv`.
- **Status of Specific Semantic Claims:**
  1. *"Mean signal of marker genes per MSP"*: **VERIFIED** per MetaGenoPolis Meteor/MSPminer profiling methodology.
  2. *"100 core marker genes"*: **UNVERIFIED** in current local file documentation (standard Meteor parameter, but unstated in workbook).
  3. *"Normalisation applied (gene length, downsizing, cross-sample normalisation)"*: **UNVERIFIED** (exact formula is not detailed in raw file text).
  4. *"Whether values are compositional"*: **UNVERIFIED** (sample sums range from 0.00006758 to 0.00034180; values are continuous intensities rather than constant-sum relative proportions, but may be constrained by sequencing depth).

### 6.2 Sample Sum Distributions:
- **All 2,340 Samples:**
  * Min: 0.000000000
  * 5th Percentile: 0.000168869
  * Median: 0.000224836
  * 95th Percentile: 0.000277432
  * Max: 0.000341801
- **Eligible 1,953 Samples:**
  * Min: 0.000067580
  * 5th Percentile: 0.000170375
  * Median: 0.000224286
  * 95th Percentile: 0.000275979
  * Max: 0.000341801
- **Smallest Non-Zero Feature Value:** `0.000000000318` ($3.18 \times 10^{-10}$). This provides the exact lower bound for selecting pseudocount scales in Prompts 03 and 04.
- **Zero-Sum Sample:** Sample `SRS2267553` (study `PRJNA389927`, `adenoma`, `to_exclude == yes`, `eligible = False`). Verified not in the eligible set.

---

## 7. Participant Duplicates and ID Collision Audit

- **True Longitudinal Pairs (28 pairs / 56 records):** Exclusively in `PRJDB4176` (YachidaS_2019, JPN). **All 28 pairs are 100% CRC patients** (pre-surgery `t1` vs post-surgery `t2`). All 28 `t2` samples have `to_exclude == 'yes'`.
- **Cross-Study Local ID Collisions (18 pairs / 36 records):** Alphanumeric identifiers (`1`, `A10`–`A15`, `C10`–`C25`) shared between unrelated patients in different BioProjects and countries.
- **Composite Key Verification:** The composite key `study_accession + "_" + individual_id` is 100% unique across all 2,340 samples, except for the 28 longitudinal pairs in `PRJDB4176`.
- **Report File:** Exported with one row per sample to `reports/participant_duplicates.csv`.

---

## 8. Processed Data Artifacts and Checksum Manifest

All processed dataset artifacts have been created deterministically:
1. `data/processed/analysis_matrix.parquet` (2,340 samples × 2,543 MSPs)
2. `data/processed/sample_metadata.csv` (2,340 samples with derived targets)
3. `data/processed/adenoma_metadata.csv` (211 isolated adenomas)
4. `data/processed/feature_annotations.csv` (2,543 GTDB r220 annotations)

Cryptographic hashes for all processed files are committed to `data/processed_manifest/checksums.json` under proposed policy `D-014`.

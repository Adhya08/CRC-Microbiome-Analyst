# Dataset Card — DATA_CARD.md

**Document ID:** DAT-001  
**Project:** CRC Analyst  
**Source Dataset:** MetaGenoPolis V16.0  
**Status:** EMPIRICALLY VERIFIED (PROMPT 02 AUDIT COMPLETE)  
**Last Updated:** 2026-11-28  

---

## 1. Dataset Provenance and Citation

- **Official Title:** Taxonomic profiles, functional profiles and manually curated metadata of human fecal metagenomes from public projects coming from colorectal cancer studies (MetaGenoPolis V16.0).
- **Persistent Identifier (DOI):** [https://doi.org/10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E)
- **Repository URL:** [https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/7IVO3E](https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/7IVO3E)
- **Publisher / Curator:** INRAE / MetaGenoPolis (France)
- **Licensing & Attribution:** Published under the **Etalab 2.0 license** (open license for French public data, compatible with Creative Commons Attribution / CC-BY). Open access, attribution required.

---

## 2. Source Files Inventory

| File Name | Purpose | Reported Dimensions / Size | Verified Dimensions | Checksum Status |
| :--- | :--- | :--- | :--- | :--- |
| `metadata_2340_CRC_cohort_20240704.xlsx` | Sample metadata, clinical classes, exclusion flags | 2,340 rows × 34 cols (main sheet) | **2,340 rows × 34 cols** (main sheet: `metadata_2340_CRC_cohort`) | **VERIFIED (SHA-256 match)** |
| `species_signal_2340_CRC_cohort_20240322.tsv` | Metagenomic abundance signals | 2,543 MSP rows × 2,340 sample cols | **2,543 MSP rows × 2,340 sample cols** (2,341 total cols) | **VERIFIED (SHA-256 match)** |
| `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` | GTDB taxonomy annotations for MSPs | 2,543 rows × 20 cols | **2,543 rows × 20 cols** | **VERIFIED (SHA-256 match)** |

---

## 3. Reported vs. Verified Figures (Audit Checklist)

> [!NOTE]
> All figures below have been empirically audited and verified by `src/crc_analyst/data_audit.py` during Prompt 02. Results are recorded in `reports/data_audit_summary.json`.

| Metric / Attribute | Reported Value | Verified Value | Status |
| :--- | :--- | :--- | :--- |
| Total Raw Samples in Metadata | 2,340 | **2,340** | **MATCH** |
| Total MSP Feature Rows in TSV | 2,543 | **2,543** | **MATCH** |
| Reported CRC Samples (Pre-exclusion) | 1,001 | **1,001** | **MATCH** |
| Reported Healthy Samples (Pre-exclusion) | 1,128 | **1,128** | **MATCH** |
| Reported Adenoma Samples (Pre-exclusion) | 211 | **211** | **MATCH** |
| Samples Flagged `excluded = yes` (Contamination) | 105 | **105** | **RESOLVED_DISCREPANCY** (legend states 104; column contains 105) |
| Samples Flagged `to_exclude = yes` (Broader) | 202 | **202** | **MATCH** |
| Reported Post-Exclusion CRC Samples | 897 | **897** | **MATCH** |
| Reported Post-Exclusion Healthy Samples | 1,056 | **1,056** | **MATCH** |
| Reported Post-Exclusion Adenoma Samples | 185 | **185** | **MATCH** |
| Reported Primary Binary Analysis Dataset | 1,953 (897 + 1,056) | **1,953** | **MATCH** |
| Missing Age Count | 218 | **218** | **MATCH** |
| Missing Gender Count | 240 | **240** | **MATCH** |
| Missing BMI Count | 270 | **270** | **MATCH** |
| Repeated Individual IDs | 46 (92 records) | **46 (92 records)** | **MATCH** (28 true timepoints, 18 cross-study ID collisions) |
| Exact ID Join: Metadata vs. TSV Columns | 100% Match Reported | **100% Match (0 diff)** | **MATCH** |
| Exact ID Join: TSV Rows vs. MSP Annotations | 100% Match Reported | **100% Match (0 diff)** | **MATCH** |

---

## 4. Known Data Risks and Discrepancies

### 4.1 Exclusion Flag Discrepancy (`excluded` vs. `to_exclude`) — RESOLVED
- **Empirical Findings:** The metadata contains 105 samples with `excluded == 'yes'` and 202 samples with `to_exclude == 'yes'`.
- **Discrepancy Resolution:** The workbook `legend` sheet states "104 samples contaminated", while the column contains 105 samples flagged `yes`. Every one of the 105 contaminated samples is subsumed within `to_exclude` (overlap = 105).
- **The 97 additional exclusions in `to_exclude`:** 22 pediatric samples (age < 18), 28 post-surgery longitudinal repeat samples (`t2`), and low-quality sequencing samples (<1M reads, <70% gut mapping).
- **Recommendation:** Adopt `to_exclude` (Policy 3) yielding a clean binary cohort of 1,953 samples (897 CRC, 1,056 Healthy).

### 4.2 Abundance Measurement Semantics — RESOLVED
- **Primary Quantification:** MetaGenoPolis quantitative metagenomic profiling pipeline (Meteor).
- **Signal Definition:** Values represent mean normalized sequencing coverage across 100 core marker genes per MSP (non-negative continuous floats, sample sums median ~0.00020, 89.80% zeros, 0 NaN/Inf/negative).
- **Impact:** They are continuous coverage signals rather than read counts or compositional proportions summing to 1.0. Log-transforms with pseudo-counts or standard scalers are mathematically valid.

### 4.3 Demographic Missingness & Shortcut Learning Risks — QUANTIFIED
- **Missingness Rates:** Age missing 218 (9.3%), Gender missing 240 (10.3%), BMI missing 270 (11.5%).
- **Batch Clustering:** Missingness is cohort-specific (e.g., PRJNA731589 has 100% missing BMI, whereas PRJEB12449 has 0% missingness).
- **Model B Guardrail:** Imputation must be fold-isolated, or demographic features must be benchmarked on complete-case subsets.

### 4.4 Cohort Confounding & Repeated Individuals — RESOLVED
- **ID Collisions Discovered:** Of the 46 repeated individual IDs (92 records):
  - 28 pairs are true longitudinal timepoints (`t1`/`t2` in PRJDB4176), where `t2` is excluded under `to_exclude`.
  - 18 pairs are cross-study ID collisions (`1`, `A10`-`A15`, `C10`-`C25`) between independent BioProjects in different countries.
  - **Mandatory Rule:** Composite participant key `study_accession + "_" + individual_id` must be used for grouping.
- **Single-Class Cohorts:** PRJNA397112 (IND, 74 healthy, 0 CRC post-exclusion) and PRJNA531273 (IND, 11 CRC, 0 healthy post-exclusion) are single-class cohorts. Grouped cross-validation must avoid unstratified evaluations that could mistake geographical diet for CRC biology.

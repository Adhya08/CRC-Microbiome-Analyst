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
| Samples Flagged `excluded = yes` (Contamination) | 105 | **105** | **DOCUMENTED_NONMATERIAL** (legend Cell C9 states 104; column contains 105; 105/105 in to_exclude) |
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

### 4.1 Exclusion Flag Discrepancy (`excluded` vs. `to_exclude`) — DOCUMENTED_NONMATERIAL
- **Empirical Findings:** The metadata contains 105 samples with `excluded == 'yes'` and 202 samples with `to_exclude == 'yes'`.
- **Legend Citation:** Workbook `metadata_2340_CRC_cohort_20240704.xlsx`, sheet `'legend'`, Cell `C9` states verbatim:
  > `"104 samples contaminated (experimental contamination between samples during sample processing)"`
- **Sample Attribution:** The 1-sample difference is an unexplained raw metadata curation note discrepancy (the zero-sum sample `SRS2267553` does not explain it, having `excluded == 'NA'`).
- **External Repository Check:** Web search on the landing page of DOI `10.57745/7IVO3E` did not identify an explicit contamination figure: marked **PENDING USER CHECK** (user may provide description text if available).
- **Non-Materiality:** Every single one of the 105 contaminated samples is strictly subsumed within `to_exclude` (overlap = 105/105, 0 diff). The difference does NOT alter the primary binary analysis cohort under `D-005` (1,953 samples).
- **The 97 Non-Contaminated Exclusions in `to_exclude` (Exact Mutually Exclusive Breakdown):**
  - Only Pediatric (`age < 18`): 19 samples (PRJNA397112).
  - Only Post-Surgery (`timepoint == 't2'`): 28 samples (PRJDB4176, all CRC).
  - Only Low QC (`low_read` or `low_map`): 50 samples.
  - Multi-reason exclusions: 3 samples are both Contamination + Pediatric (SRS2407689, SRS2407703, SRS2407705) and 5 samples are both Contamination + Low QC (SRS4597858, SRS4597854, SRS2407742, SRS9032164, SRS9032045).
  - Total accounted for: 97 + 19 + 28 + 50 + 3 + 5 = 202 samples.

### 4.2 Abundance Measurement Semantics — SUB-CLAIM BREAKDOWN
- **Documentation Evidence:**
  - Raw workbook sheet `'legend'`, Cell `C7`: `"MGS: number of species detected"` and Cell `C5`: `"gut_mapped_read_count / gut_mapped_pc: number of mapped reads and percentage onto gut catalogue"`.
  - Recherche Data Gouv repository (DOI `10.57745/7IVO3E`), file: `species_signal_2340_CRC_cohort_20240322.tsv`.
- **Sub-Claim Status:**
  1. *Mean signal of marker genes per MSP:* **VERIFIED** per MetaGenoPolis Meteor/MSPminer profiling pipeline.
  2. *100 core marker genes:* **UNVERIFIED** in current local file documentation.
  3. *Normalisation applied (gene length, downsizing, cross-sample normalisation):* **UNVERIFIED** (exact formula is not detailed in the raw legend).
  4. *Whether values are compositional:* **UNVERIFIED** (values are continuous intensities rather than constant-sum relative proportions; sample sums range between 0.000067 and 0.000341 in eligible set, but sequencing depth simplex constraints cannot be ruled out without further evidence).
- **Per-Sample Sum Distributions (Eligible Set Only, N=1,953):**
  - Min: `0.000067580`
  - 5th Percentile: `0.000170375`
  - Median: `0.000224286`
  - 95th Percentile: `0.000275979`
  - Max: `0.000341801`
- **Smallest Non-Zero Feature Value:** `0.000000000318` ($3.18 \times 10^{-10}$), providing the baseline floor for pseudocount selection in Prompts 03/04.
- **Zero-Sum Sample:** Sample `SRS2267553` (PRJNA389927, adenoma) has a total sum of 0.0. It is flagged `to_exclude == 'yes'` and is strictly NOT in the eligible set.

### 4.3 Demographic Missingness & Shortcut Learning Risks — QUANTIFIED
- **Overall Missingness:** Age missing 218 (9.3%), Gender missing 240 (10.3%), BMI missing 270 (11.5%).
- **Cohort-Specific Missingness Patterns:**
  - `PRJNA763023` (N=200): 100% missing Age, Gender, and BMI.
  - `PRJNA608088` (N=18): 100% missing Age and BMI; 66.7% missing Gender.
  - `PRJNA447983` (N=140): 19.3% missing Gender, 22.9% missing BMI, 0% missing Age.
  - `PRJNA731589` (N=161): 0% missing Age, 0.6% missing Gender, 0% missing BMI.
- **Shortcut Learning Alert:** Whole-cohort missingness functions as a cohort-identifying shortcut. Fold-level imputation does not prevent models from exploiting study-specific missingness signatures. Inclusion of demographics in Model B is strictly deferred to Prompt 05 evaluation.

### 4.4 Cohort Confounding & Repeated Individuals — RESOLVED
- **Cohort Granularity:** Documented at both study accession level (15 studies) and subcohort level (17 `study_accession_country` groups in `reports/cohort_class_distribution.csv`).
- **Single-Class Cohorts:** `PRJNA397112_IND` (74 Healthy, 0 CRC post-exclusion) and `PRJNA531273_IND` (11 CRC, 0 Healthy post-exclusion) are single-class cohorts. Naive cross-validation risks learning geographical/dietary differences rather than CRC pathology.
- **Repeated Individuals (46 IDs / 92 Records):**
  - 28 longitudinal pairs in `PRJDB4176` (YachidaS_2019, JPN) are **100% CRC** (pre-surgery `t1` vs post-surgery `t2`). All `t2` samples are excluded under `to_exclude == 'yes'`.
  - 18 pairs are cross-study local ID collisions (`1`, `A10`–`A15`, `C10`–`C25`) across independent BioProjects in different countries.
  - **Composite Key:** `study_accession + "_" + individual_id` is 100% unique across all 2,340 samples except for the 28 longitudinal pairs. Exported with one row per sample to `reports/participant_duplicates.csv`.

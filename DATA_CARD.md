# Dataset Card — DATA_CARD.md

**Document ID:** DAT-001  
**Project:** CRC Analyst  
**Source Dataset:** MetaGenoPolis V16.0  
**Status:** REPORTED / PENDING VERIFICATION AUDIT (PROMPT 02)  
**Last Updated:** 2026-11-28  

---

## 1. Dataset Provenance and Citation

- **Official Title:** Taxonomic profiles, functional profiles and manually curated metadata of human fecal metagenomes from public projects coming from colorectal cancer studies (MetaGenoPolis V16.0).
- **Persistent Identifier (DOI):** [https://doi.org/10.57745/7IVO3E](https://doi.org/10.57745/7IVO3E)
- **Repository URL:** [https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/7IVO3E](https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/7IVO3E)
- **Publisher / Curator:** INRAE / MetaGenoPolis (France)
- **Licensing & Attribution:** Needs formal verification in Prompt 02 before distributing any demo samples.

---

## 2. Source Files Inventory

| File Name | Purpose | Reported Dimensions / Size | Verified Dimensions | Checksum Status |
| :--- | :--- | :--- | :--- | :--- |
| `metadata_2340_CRC_cohort_20240704.xlsx` | Sample metadata, clinical classes, exclusion flags | 2,340 rows × 34 cols (main sheet) | *Pending Audit (P02)* | *Pending Checksum (P01)* |
| `species_signal_2340_CRC_cohort_20240322.tsv` | Metagenomic abundance signals | 2,543 MSP rows × 2,340 sample cols | *Pending Audit (P02)* | *Pending Checksum (P01)* |
| `MSP_set_ref_oss_gss_status_612_ref_paper_20250220_gtdb_220.tsv` | GTDB taxonomy annotations for MSPs | 2,543 rows × 20 cols | *Pending Audit (P02)* | *Pending Checksum (P01)* |

---

## 3. Reported vs. Verified Figures (Audit Checklist)

> [!WARNING]
> All figures below represent reported figures from preliminary project notes. None of these counts may be stated as established facts until verified programmatically during Prompt 02.

| Metric / Attribute | Reported Value | Verified Value | Status |
| :--- | :--- | :--- | :--- |
| Total Raw Samples in Metadata | 2,340 | *Pending audit* | REPORTED, NOT VERIFIED |
| Total MSP Feature Rows in TSV | 2,543 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported CRC Samples (Pre-exclusion) | 1,001 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Healthy Samples (Pre-exclusion) | 1,128 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Adenoma Samples (Pre-exclusion) | 211 | *Pending audit* | REPORTED, NOT VERIFIED |
| Samples Flagged `excluded = yes` (Contamination) | 105 | *Pending audit* | REPORTED, NOT VERIFIED |
| Samples Flagged `to_exclude = yes` (Broader) | 202 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Post-Exclusion CRC Samples | 897 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Post-Exclusion Healthy Samples | 1,056 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Post-Exclusion Adenoma Samples | 185 | *Pending audit* | REPORTED, NOT VERIFIED |
| Reported Primary Binary Analysis Dataset | 1,953 (897 + 1,056) | *Pending audit* | REPORTED, NOT VERIFIED |
| Missing Age Count | 218 | *Pending audit* | REPORTED, NOT VERIFIED |
| Missing Gender Count | 240 | *Pending audit* | REPORTED, NOT VERIFIED |
| Missing BMI Count | 270 | *Pending audit* | REPORTED, NOT VERIFIED |
| Repeated Individual IDs | 46 (92 records) | *Pending audit* | REPORTED, NOT VERIFIED |
| Exact ID Join: Metadata vs. TSV Columns | 100% Match Reported | *Pending audit* | REPORTED, NOT VERIFIED |
| Exact ID Join: TSV Rows vs. MSP Annotations | 100% Match Reported | *Pending audit* | REPORTED, NOT VERIFIED |

---

## 4. Known Data Risks and Discrepancies

### 4.1 Exclusion Flag Discrepancy (`excluded` vs. `to_exclude`)
- The metadata includes two distinct exclusion flags:
  - `excluded`: Specifically marks contamination.
  - `to_exclude`: Broader flag encompassing contamination, low high-quality reads, age under 18, and post-surgery repeat samples.
- **Unresolved Issue:** A reported numerical discrepancy between the contamination counts in the metadata and the dataset repository description must be investigated and documented in Prompt 02.

### 4.2 Abundance Measurement Semantics
- Primary documentation must be consulted to establish whether TSV values represent:
  - Relative abundances (summing to 1 or 100).
  - Raw sequencing read counts.
  - Normalized gene-count signals.
- **Impact:** Mathematical transformations (such as Centered Log-Ratio or log transformations) cannot be safely selected until abundance semantics are empirically verified.

### 4.3 Demographic Missingness & Shortcut Learning Risks
- Substantial missingness in Age, Gender, and BMI may introduce selection bias or missingness shortcuts if missingness correlates with cohort or cancer label.
- Model B (demographics) must evaluate demographic features on matched-sample subsets before inclusion.

### 4.4 Cohort Confounding & Repeated Individuals
- MetaGenoPolis aggregates multiple independent studies from different countries.
- If certain cohorts contain exclusively CRC or exclusively Healthy participants, models may learn country/cohort batch artifacts rather than biological CRC associations.
- Repeated individuals (reported 46 participants) must remain within identical training/test partitions to prevent optimistic performance leakage.

# Input Contract Specification: Microbiome Profile (Prompt 08)

**Document ID:** CTR-001  
**Version:** 1.0.0  
**Effective Date:** 2026-11-28  
**Scope:** Colorectal Cancer Microbiome Assessment Input Format  

---

## 1. Overview
The CRC Microbiome Analyst requires a standardized stool metagenomic taxonomic profile representing Metagenomic Species Pan-genomes (MSP) relative abundances derived from shotgun sequencing.

This contract defines the strict formatting, structural, numeric, and security constraints required for accepted input files.

---

## 2. File Format and Transport Constraints

| Parameter | Specification | Error Code on Failure |
| :--- | :--- | :--- |
| **File Format** | Plain text Comma-Separated Values (`.csv`) | `E_FILE_TYPE` |
| **Character Encoding** | Strict `UTF-8` (no BOM) | `E_FILE_TYPE` |
| **Maximum File Size** | 5,242,880 bytes (5.0 MB) | `E_FILE_SIZE` |
| **Delimiter** | Single comma (`,`) | `E_FILE_TYPE` |
| **Line Terminator** | Standard CRLF (`\r\n`) or LF (`\n`) | `E_FILE_TYPE` |
| **Quoting** | Optional quotes, must not contain formula injection | `E_FORMULA_INJECTION` |

---

## 3. Row Structure

- **Header Row:** The first row must contain exact column names.
- **Data Rows:** Exactly one sample row per upload file. If multiple rows are uploaded, the first valid row is analyzed and a multi-row warning is issued.
- **Empty Lines:** Empty lines are rejected with `E_EMPTY_FILE`.

---

## 4. Column Schema

The upload file must contain **2,543 required taxonomic abundance columns**:
- Column identifiers: `msp_0001` through `msp_2957` (prevalence-filtered subset matching `models/final/feature_schema.json`).
- Case-insensitivity: Column names are case-folded to lowercase for matching.
- **Optional Metadata Column:** `sample_id` (alphanumeric string up to 64 characters, safe characters `[a-zA-Z0-9_\-]`).
- **Missing Columns:** If any of the 2,543 required features is missing, validation fails immediately with `E_MISSING_FEATURES`.
- **Column Order:** Column order in the input file is arbitrary; the validator deterministically reorders columns to match `feature_schema.json`.

---

## 5. Abundance Semantics and Numeric Bounds

1. **Relative Abundance Units:** Values represent percentage relative abundance normalized in $[0.0, 100.0]$.
2. **Biological Absence:** Values of `0.0` explicitly denote biological non-detection / absence. Zeros are valid and preserved.
3. **Missing Values:** Blank cells, `NA`, `NaN`, `null`, or missing values are strictly forbidden (`E_NON_FINITE_VALUE`). Imputation is never performed silently on user uploads.
4. **Non-Numeric Characters:** Non-numeric tokens (except header and optional `sample_id`) trigger `E_NON_NUMERIC_VALUE`.
5. **Non-Negative Constraint:** Every abundance value $x$ must satisfy $x \ge 0.0$. Negative values trigger `E_NEGATIVE_ABUNDANCE`.
6. **Row Sum Plausibility Warning:** The sum of relative abundances for a biological sample is expected to be approximately 100%. If $\sum x_i < 70.0$ or $\sum x_i > 110.0$, a validation warning `W_SUM_PLAUSIBILITY` is recorded, but validation does not fail.

---

## 6. Security & Formula Injection Protections

To protect against spreadsheet formula injection (CSV Injection / CWE-1236):
- Any cell starting with `=`, `+`, `@`, or `-` followed by non-digits is strictly rejected with `E_FORMULA_INJECTION`.

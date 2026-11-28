# CRC Analyst — Preprocessing Architecture & Feature Engineering Design

**Document ID:** REP-PREPROC-001  
**Status:** DRAFT & SPECIFICATION (Prompt 03-K / Task 8)  
**Author:** Antigravity Autonomous Agent  
**Date:** 2026-11-28  
**Scope:** Design specification for transformation pipelines. **No feature fitting is performed in this phase.**

---

## 1. Context and Verified Abundance Semantics

As verified in the Prompt 02 Scientific Data Audit (`reports/data_audit_report.md`):
- **Feature Space:** 2,543 Metagenomic Species Pan-proteome (MSP) relative abundance signals.
- **Sparsity:** Exactly **92.5%** of all matrix entries are zero ($5,502,408$ zero values out of $5,950,620$ total entries).
- **Abundance Range:**
  - Minimum observed non-zero relative abundance: $3.18182 \times 10^{-10}$
  - Median non-zero relative abundance: $5.26 \times 10^{-5}$
  - Maximum observed relative abundance: $0.7816$ (dominant gut species)
- **Sum-to-1 Property:** Raw relative abundance sums per sample range from $0.0506$ to $0.8409$ (reflecting uncharacterized or unmapped reads).

---

## 2. Evaluation of Candidate Transformations

We evaluate four candidate mathematical representations of metagenomic species abundance:

### Transformation 1: Raw Relative Abundance (Baseline)
$$x_{ij} \in [0, 1]$$
- **Properties:** Preserves original biological scale; leaves zeros unchanged; preserves tree-based splitting heuristics (e.g., Random Forest, XGBoost, LightGBM).
- **Suitability:** **High for tree ensembles**; suboptimal for linear models (Logistic Regression, ElasticNet) and distance-based kernels (SVM).

---

### Transformation 2: Renormalisation (Sum-to-One Rescaling)
$$x'_{ij} = \frac{x_{ij}}{\sum_{k=1}^P x_{ik}}$$
- **Properties:** Standardizes total profiled bacterial mass per sample to $1.0$.
- **Suitability:** Useful after prevalence filtering or feature selection when a subset of MSPs is retained.
- **Caveat:** Renormalizing before prevalence filtering alters relative abundance rankings across samples. Must be fitted/calculated consistently within training folds.

---

### Transformation 3: Log10 Transformation with Justified Pseudocount
$$z_{ij} = \log_{10}(x_{ij} + \epsilon)$$
- **Justification of Pseudocount ($\epsilon$):**
  - Standard arbitrary pseudocounts ($\epsilon = 1.0$) compress microbiome relative abundances ($[0, 1]$) into a tiny dynamic range near zero ($\log_{10}(1.0001) \approx 0.000043$), destroying variance.
  - Setting $\epsilon$ to half the minimum non-zero abundance ($\epsilon = \frac{1}{2} \min(x_{>0}) \approx 1.59 \times 10^{-10}$) preserves the full dynamic range of rare taxa over 10 orders of magnitude.
  - Setting $\epsilon = 1.0 \times 10^{-6}$ provides stable numerical flooring below the 5th percentile of non-zero abundance ($1.7 \times 10^{-6}$), preventing extreme negative out-of-distribution values for zero-abundance species.
- **Suitability:** **Mandatory for linear baselines** (L1-penalized Logistic Regression / ElasticNet) to stabilize heavy-tailed, highly skewed abundance distributions.

---

### Transformation 4: Centered Log-Ratio (CLR)
$$\text{clr}(x_i) = \left[ \log \frac{x_{i1}}{g(x_i)}, \dots, \log \frac{x_{iP}}{g(x_i)} \right], \quad g(x_i) = \left( \prod_{k=1}^P x_{ik} \right)^{1/P}$$
- **Compositional Rationale:** Aitchison's geometry maps compositional simplex data into real Euclidean space, removing negative correlation bias.
- **Severe Caveat on 92.5% Sparsity:**
  - Standard CLR requires all components to be strictly positive ($x_{ik} > 0$).
  - Imputing zeros with simple pseudocounts when 92.5% of entries are zero artificially distorts the geometric mean $g(x_i)$, making the transformation heavily dependent on the chosen pseudocount.
  - Modified CLR (robust CLR / rCLR) calculates $g(x_i)$ only over non-zero taxa:
    $$g_{nz}(x_i) = \exp \left( \frac{1}{|K_i|} \sum_{k \in K_i} \log x_{ik} \right)$$
- **Recommendation:** rCLR may be evaluated as an experimental feature engineering branch in Model B (Prompt 05), but **will not be used as the primary baseline in Model A**.

---

## 3. Strict In-Fold Fitting Rules (Anti-Leakage Architecture)

In compliance with `RULES.md` Rule 1.1 and `ARCHITECTURE.md`, every data-dependent preprocessing operation must be fitted strictly inside training folds:

| Preprocessing Step | Fitting Scope | Target / Parameters | Leakage Risk if Performed Globally |
| :--- | :--- | :--- | :--- |
| **Prevalence Filtering** | Training fold only | Taxa present in $\ge 5\%$ of training samples | Leaks presence of rare taxa from validation/test sets |
| **Abundance Imputation / Pseudocount** | Fixed rule | Pinned constant ($\epsilon = 1.0 \times 10^{-6}$) | Zero variance leakage |
| **Standardization (Z-score)** | Training fold only | Mean $\mu_{\text{train}}$ and variance $\sigma^2_{\text{train}}$ | Leaks sample moments from validation/test sets |
| **Feature Selection (e.g. Mutual Info / Lasso)** | Training fold only | Selected MSP feature mask | **CRITICAL LEAKAGE:** Optimizes feature set on test outcomes |
| **Probability Calibration (Platt / Isotonic)** | Training / In-fold val | Sigmoid / Step calibrator parameters | Artificially inflates Brier score and calibration curves |
| **Operating Threshold Tuning** | Training / In-fold val | Probability threshold $p^*$ at $90\%$ specificity | Yields over-optimistic operational sensitivities |

---

## 4. Proposed Preprocessing Pipelines for Downstream Phases

### Pipeline A (Model A — Baseline Microbiome Linear / Regularized):
1. **Prevalence Filter:** Retain MSPs present in $\ge 5\%$ of training fold samples.
2. **Log-Transform:** $z = \log_{10}(x + 10^{-6})$.
3. **StandardScaler:** Zero-mean, unit-variance scaling fitted on training fold.
4. **Classifier:** L1-regularized Logistic Regression / ElasticNet with in-fold cross-validated penalty $\lambda$.

### Pipeline B (Model B — Tree Ensemble & Comparator Models):
1. **Prevalence Filter:** Retain MSPs present in $\ge 2\%$ of training fold samples.
2. **Feature Selector:** Top 100–200 MSPs ranked by in-fold cross-validated importance or stability selection.
3. **Classifier:** Random Forest / LightGBM / XGBoost operating directly on relative abundance or log-transformed abundance.
4. **Calibrator:** In-fold cross-validated Platt scaling (Sigmoid) fitted on out-of-fold validation probabilities.

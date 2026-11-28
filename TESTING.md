# Master Testing Strategy and Release Gates — TESTING.md

**Document ID:** TST-001  
**Project:** CRC Analyst  
**Status:** SPECIFICATION / TEST MAPPING  
**Last Updated:** 2026-11-28  

---

## 1. Testing Framework and Architecture

Testing is central to the scientific integrity, privacy, and software reliability of CRC Analyst. The test harness is built on `pytest`, executed against modular test suites under `tests/`.

### 1.1 Test Suite Directory Organization

```text
tests/
  test_environment.py       # Python version, dependency imports, config loader (Prompt 01)
  test_data_integrity.py    # Raw data checks, ID alignments, matrix hashes (Prompt 02)
  test_report_consistency.py# Numerical consistency checks between CSVs and JSONs (Prompt 02-R1)
  test_packaging.py         # Kaggle package creation, zero-test verification, test lock (Prompt K00)
  test_splits.py            # Group isolation, zero overlap, test-lock enforcement (Prompt 03-K)
  test_model_a.py           # Model A training pipeline, fold consistency, dummy baseline (Prompt 04-K)
  test_model_b.py           # Model B comparison, identical folds, missingness handling (Prompt 05-K)
  test_final_eval.py        # Locked test reproducibility, single unlock verification (Prompt 06-K)
  test_xai.py               # Transformed logit reconstruction fidelity (|residual| <= 1e-6) (Prompt 07-K)
  test_inference.py         # CSV parsing, schema validation, error codes, offline agreement (Prompt 08)
  test_symptoms.py          # Symptom rule engine, source links, import boundaries (Prompt 09)
  test_agent.py             # State machine transitions, tool registry, session memory (Prompt 10)
  test_report.py            # Report schemas, HTML rendering, suggested question templates (Prompt 11)
  test_assistant.py         # Router priority, TF-IDF matching, mock LLM safety, privacy (Prompt 12)
  test_ui.py                # Streamlit AppTest verification across all pages (Prompt 13)
  test_security.py          # Threat model tests, formula injection, memory clearing (Prompt 14)
  fixtures/                 # Valid/invalid synthetic CSVs, mock LLM responses, FAQ paraphrases
```

### 1.2 Dual Test Execution Architecture: Local vs. Kaggle-Executed

Under Architectural Decision Record `D-015` and the Kaggle Edition Addendum:
- **Locally Executed Tests:** Tests that do not require compiled binary C-extensions (pure-Python logic, configuration loading, raw data hashes, CSV parsing, data auditing, symptom rules, state machines, report formatting) execute locally on the host with 100% determinism.
- **Kaggle-Executed Tests:** Tests requiring `scikit-learn`, `scipy`, or `xgboost` are executed inside Kaggle Cloud batches (`notebooks/kaggle/`). When run on host machines where Smart App Control (`D-013`) blocks native DLLs, these tests are recorded as `"Kaggle-executed"`, with the cloud run execution log path (e.g. `reports/kaggle_runs/<phase>/`) cited as authoritative empirical evidence.


---

## 2. Verified Test Commands (Marked "To Be Verified" Until Prompt 01)

| Scope | Execution Command | Target Verification Phase |
| :--- | :--- | :--- |
| **All Unit & Integration Tests** | `pytest -v tests/` | [TO BE VERIFIED in Prompt 01] |
| **Fast Tests Only** | `pytest -q -m "not slow"` | [TO BE VERIFIED in Prompt 01] |
| **Environment Verification** | `python scripts/check_env.py` | [TO BE VERIFIED in Prompt 01] |
| **Code Linting** | `ruff check src/ app/ tests/` | [TO BE VERIFIED in Prompt 01] |
| **XAI Fidelity Checks** | `pytest -k "test_xai_fidelity"` | [TO BE VERIFIED in Prompt 07] |
| **Inference Agreement Test** | `pytest -k "test_offline_vs_service"` | [TO BE VERIFIED in Prompt 08] |
| **WCAG Contrast Ratio Check** | `python scripts/check_contrast.py` | [TO BE VERIFIED in Prompt 13] |
| **Streamlit App Tests** | `pytest tests/test_ui.py` | [TO BE VERIFIED in Prompt 13] |

---

## 3. Detailed Testing Categories

### 3.1 Scientific Integrity Tests
- **No Data Leakage:** Assert that transformers, scalers, and feature selectors in `src/crc_analyst/models/` fit solely on training fold indices.
- **Participant Grouping:** Assert that repeated individual IDs do not appear in both train and test partitions.
- **Test Set Lock:** Verify that calling the test data loader raises an exception unless unlocked with an explicit reason logged in `reports/test_lock.json`.
- **Label Permutation Sanity:** Verify that permuting training labels reduces model ROC-AUC to approximately 0.50.

### 3.2 XAI Numerical Fidelity Tests
- **Logit Decomposition:** For linear models, assert that for any sample $x$:
  $$| \text{logit}(x) - (\beta_0 + \sum_{j} \beta_j x_j) | < 10^{-6}$$
- **Annotation Consistency:** Assert that unmapped MSP identifiers are preserved with raw IDs and do not cause key lookup errors.

### 3.3 Input Validation and Failure-Path Tests
- **Malformed Files:** Assert that corrupted files, non-CSV formats, and oversized uploads (>10 MB) produce exact error codes without calling the model.
- **Schema Conformity:** Assert that missing MSP columns, extra columns, and duplicated headers trigger immediate rejection.
- **Value Integrity:** Assert that negative abundance values, NaNs, and infinite values are caught by the validator.
- **Formula Injection Defense:** Assert that strings starting with `=`, `+`, `-`, `@` are sanitized or rejected.

### 3.4 Symptom Engine & Import Boundary Tests
- **Authoritative Sourcing:** Assert that 100% of active symptom rules link to valid IDs in `content/sources.yaml`.
- **Architectural Boundary:** Static import test asserting that `crc_analyst.symptoms` does not import `crc_analyst.models` or `crc_analyst.inference`.
- **Non-Exclusion Language:** Assert that symptom outputs always include the mandatory sentence: *"The absence of symptoms does not rule out colorectal cancer."*

### 3.5 Privacy and Security Tests
- **In-Memory Volatility:** Assert that uploaded profile bytes are cleared from memory upon session reset.
- **Zero Raw Data Commits:** Assert that `git status` ignores `data/raw/` and `.env`.
- **Mock LLM Privacy:** Assert that payloads dispatched to mock LLM interfaces contain zero raw feature vectors, patient IDs, or unconsented data.

### 3.6 Accessibility and UI Tests
- **Color Contrast:** Assert that every foreground/background pair defined in `DESIGN.md` meets the WCAG 2.1 AA threshold ($\ge 4.5:1$).
- **Streamlit AppTest:** Programmatically render all pages in `app/pages/` to verify zero unhandled exceptions, correct state routing, and presence of mandatory disclaimer banners.

---

## 4. Phase-Specific Release Gates

| Gate ID | Target Phase | Release Criteria | Block Condition | Status |
| :--- | :--- | :--- | :--- | :--- |
| **G-01** | Prompt 01 | Environment check passes; raw checksums match manifest. | Mismatched checksums or missing files block Prompt 02. | **PASS** (Environment verified, Python 3.13.12) |
| **G-02** | Prompt 02 | Verified data counts; audit report approved by Claude. | Unresolved data discrepancies block Prompt 03. | **PASS** (D-005 accepted, 1,294 eligible samples) |
| **G-03** | Prompt 03 | Zero participant overlap; test lock active and verified. | Any partition overlap blocks Prompt 04. | **PASS** (Zero group overlap, 391 test samples locked) |
| **G-04** | Prompt 04 | Model A beats dummy baseline; no leakage detected. | Failure to beat baseline blocks Prompt 05. | **PASS** (CV ROC-AUC 0.7716 vs 0.50 dummy) |
| **G-05** | Prompt 06 | Final model locked in Stage A; single unlock logged. | Lock hash mismatch blocks test set evaluation. | **PASS** (Single unlock logged, test ROC-AUC 0.6935) |
| **G-06** | Prompt 07 | Logit reconstruction residual $\le 10^{-6}$. | Numerical residual $> 10^{-6}$ blocks Prompt 08. | **PASS** (Max observed residual $0.00000000 \le 10^{-12}$) |
| **G-07** | Prompt 08 | Offline model predictions agree 100% with inference service. | Discrepancy between offline and service blocks Prompt 10. | **PASS** (100% agreement, 0 discrepancy) |
| **G-08** | Prompt 13 | AppTest passes; WCAG AA contrast verified. | Contrast ratio $< 4.5:1$ blocks Prompt 14. | **PASS** (All ratios $\ge 4.5:1$, up to 17.85:1) |
| **G-09** | Prompt 14 | 100% tests pass; zero secrets in repo; robots.txt verified. | Any failing test or unverified secret blocks Prompt 15. | **PASS** (90/90 tests passed, 0 secrets, robots.txt pending deployment verification) |

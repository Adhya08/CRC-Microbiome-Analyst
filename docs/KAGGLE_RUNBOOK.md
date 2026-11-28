# Kaggle Standard Operating Runbook — CRC Analyst

**Document ID:** RB-KAG-001  
**Project:** CRC Analyst  
**Authority:** Architectural Decision Records `D-015`, `D-016`, `D-017`  
**Status:** ACTIVE LIVING MANUAL  
**Last Verified:** 2026-11-28  

---

## 1. Operating Rules & Security Boundaries

1. **Private by Default:** All Kaggle datasets and notebooks created for CRC Analyst must be set to **Private** (`"isPrivate": true`). Never make benchmark artifacts public.
2. **CPU Accelerator by Default (`D-016`):** Scikit-learn Logistic Regression (Model A) and Random Forest are strictly CPU algorithms. Keep the accelerator set to **None (CPU)**. Only turn on a GPU (e.g. Nvidia T4) if running an approved comparator (e.g. XGBoost in Prompt 05-K).
3. **Never Upload to Kaggle:**
   - Secrets, API keys, or credentials (`.env`, `kaggle.json`, private tokens).
   - Raw sequencing or raw clinic files (`data/raw/*`).
   - The final test partition during development (Phases 04–06 Stage A).
4. **Reproducibility & Idempotence:**
   - Every execution is fixed with `GLOBAL_SEED=42`.
   - If a Kaggle session dies or times out: simply restart and re-run. All pipelines are idempotent.
5. **Two Execution Modes Available:**
   - **Mode 1 (Automated CLI):** Automated via `python scripts/kaggle_push.py` and `python scripts/kaggle_monitor.py`.
   - **Mode 2 (Manual Kaggle UI):** Performed via the web browser as documented below.

---

## 2. Manual Step-by-Step UI Workflow

### Step 1: BUILD (Local Antigravity)
Before running anything on Kaggle, the local machine creates verified zip packages:
```powershell
# 1. Package codebase
python scripts/package_for_kaggle.py --mode code

# 2. Package data for the active phase
# For Prompt 03-K:
python scripts/package_for_kaggle.py --mode full-processed
# For Prompts 04-K, 05-K, 06-K Stage A:
python scripts/package_for_kaggle.py --mode dev-data
```
*Outputs are saved to `kaggle/packages/` with SHA-256 manifests.*

---

### Step 2: Upload Datasets to Kaggle UI
1. Navigate to **[kaggle.com/datasets](https://www.kaggle.com/datasets)**.
2. Click **New Dataset** (top right).
3. Enter title:
   - For code: `crc-analyst-code`
   - For data: `crc-analyst-data-full` (or `crc-analyst-data-dev`)
4. Drag and drop the corresponding `.zip` file from `kaggle/packages/`.
5. Under **Dataset Settings**, ensure **Private** is selected.
6. Click **Create**.

---

### Step 3: Create & Configure Notebook
1. Navigate to **[kaggle.com/code](https://www.kaggle.com/code)** and click **New Notebook**.
2. Set notebook title: e.g. `CRC Analyst - Phase <phase>`.
3. In the right-hand panel (**Notebook Options**):
   - **Accelerator:** Set to **None (CPU)**.
   - **Internet:** **On** (if pip install of specific pinned versions is required) or **Off**.
   - **Environment:** Pin to Original environment or Latest.
4. Click **+ Add Input** (top right of right panel):
   - Search for **Your Work** $\rightarrow$ **Datasets**.
   - Select and attach `crc-analyst-code` and `crc-analyst-data-<mode>`.

---

### Step 4: Execute & Save Version
1. Run the phase runner code in the notebook cells (e.g. `python -m crc_analyst.kaggle_runtime smoke` or `run_03_splits.py`).
2. Verify all input hash checks report **`PASS`**.
3. Once cells execute successfully, click **Save Version** (top right).
4. Version type: **Save & Run All (Commit)**.
5. Wait for the background commit to complete.

---

### Step 5: Download Outputs (For INGEST)
1. Open the completed notebook version page.
2. Navigate to the **Output** tab.
3. Download the generated output zip: `<phase>_outputs.zip`.
4. Place the downloaded archive into the repository at:
   ```text
   reports/kaggle_runs/<phase>/<phase>_outputs.zip
   ```
5. Download the executed `.ipynb` notebook and save to:
   ```text
   reports/kaggle_runs/<phase>/executed_notebook.ipynb
   ```

---

### Step 6: INGEST (Local Antigravity)
Invoke the INGEST phase to verify hashes and update living documents:
```powershell
# Ingest and verify
python scripts/ingest_kaggle_run.py --phase <phase>
```

---

## 3. Human Pre-Flight Checklist

Before clicking Run or Push on Kaggle, verify:
- [ ] Dataset visibility is set to **Private**.
- [ ] Notebook visibility is set to **Private**.
- [ ] No `.env` or `kaggle.json` files are included.
- [ ] If in development (Phases 04–06A), package is `dev-data` with **ZERO test rows**.
- [ ] CPU accelerator is selected (unless explicitly running GPU comparator).
- [ ] Execution random seed is fixed (`42`).

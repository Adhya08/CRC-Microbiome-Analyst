# CRC Analyst — Kaggle Edition Addendum (amends Prompts 03–08, 14, 15)

**Purpose:** run model training/evaluation on Kaggle instead of the local Windows machine, without weakening any scientific safeguard.
**Where this file goes:** `docs/source/CRC_Analyst_Kaggle_Addendum.md` in your repository, next to the original prompt pack. Each prompt below tells Antigravity to read the base prompt in the pack and apply the amendments here; where they conflict, **this addendum wins**.

---

## 0. Read this first

**GPU honesty.** The baseline (regularised logistic regression on about 1,953 samples × 2,543 features) and the optional Random Forest are scikit-learn CPU models. A Kaggle GPU will not speed them up, and GPU runs add non-determinism. So the plan is: **use Kaggle mainly for its working Python environment (CPU session by default)**, which also removes your Windows Smart App Control blocker for training. Turn on a GPU accelerator only if you later add a GPU-capable comparator (e.g., XGBoost/LightGBM). Even then, keep Model A on CPU so results are deterministic and match the inference environment. Check Kaggle's current session, storage, accelerator and internet limits in its UI/docs; do not assume numbers.

**Two roles, three steps per phase.**
1. **BUILD (Antigravity, local):** writes code, tests, configs and the Kaggle packages. Cannot train.
2. **RUN (you, on Kaggle):** upload packages as private datasets, run the generated notebook, download the outputs zip.
3. **INGEST (Antigravity, local):** verifies hashes of the returned files, places them in the repo, runs whatever tests the local machine can run, updates docs.

Each prompt below is pasted twice (BUILD, then INGEST) by changing the single `MODE:` line at the top.

**The test set is physically removed from Kaggle during development.** Phases 04–06 Stage A use a package that contains **no test rows at all**. Test rows are uploaded only in Prompt 06 Stage B, after you type the go-ahead. This is stronger than the software lock alone.

**Two things you must still solve locally:** (a) the Streamlit app and inference service must load the saved model, so the local or deployment environment needs **the same scikit-learn version Kaggle used** (recorded in `kaggle_env.json`); (b) your D-013 blocker (Smart App Control) must be solved by WSL2/container/another machine, or by the portable-export option in Prompt 08-K. Training on Kaggle does not fix this.

**If you have not run 02-R1:** run it first. Items 1–9 (D-005 accepted, report corrections, cohort granularity, git hygiene) still apply. Items 10–11 (environment import test, near-duplicate scan) now run on Kaggle inside Prompt 03-K.

## 1. Kaggle standing rules (embedded in each prompt)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

---

## PROMPT K00 — Kaggle execution protocol, packaging and runner (run before 03)

`````markdown
# PROMPT K00 — Kaggle execution protocol and packaging tools
MODE: BUILD   (change to INGEST only when you return a Kaggle smoke-test output)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Phase and goal
Create the tooling and documentation so every later phase can be executed on Kaggle reproducibly and returned for verification. No data analysis changes, no training.

## Read
All governance files; docs/source/CRC_Analyst_Kaggle_Addendum.md; ARCHITECTURE.md; DECISIONS.md D-011, D-013; data/raw_manifest/checksums.json.

## MODE: BUILD tasks
1. DECISIONS.md: add D-015 (ACCEPTED by user instruction in this prompt): "Model training and evaluation execute on Kaggle; local machine builds, packages, ingests and verifies." Add D-016 (PROPOSED): "Kaggle sessions default to CPU; GPU only for an optional GPU-capable comparator, never for Model A." Add D-017 (PROPOSED): "Inference environment pins the scikit-learn/numpy/pandas versions recorded from the Kaggle run; optional portable linear-model export (see Prompt 08-K)". Update D-013 to state that training no longer depends on the local Smart App Control issue but local inference/app still needs a working environment. Update ARCHITECTURE.md (training vs inference separation now spans two environments), AGENTS.md (commands: package, ingest), TESTING.md (tests that need scikit-learn are marked "Kaggle-executed" when the local import fails, with the log path as evidence).
2. scripts/package_for_kaggle.py with modes, each writing a zip plus a manifest (file, size, sha256, creation time, git commit if available) and refusing to include .env, secrets, raw data, .git, __pycache__:
   - `code`: src/, configs/, scripts/, pyproject/requirements files, tests/.
   - `full-processed`: analysis_matrix.parquet, sample_metadata.csv, feature_annotations.csv, data/raw_manifest/checksums.json (used ONLY by Prompt 03-K to generate splits).
   - `dev-data`: same files but with every TEST-partition sample row REMOVED from the matrix and metadata, and the test rows' class/target blanked in the split manifest (use reports/split_manifest.csv; fail if the manifest does not exist yet). After building, the script re-opens the package and asserts that zero test sample IDs are present in the matrix and metadata and that no test label exists anywhere.
   - `test-only`: test-partition matrix rows + labels + split manifest. REFUSES to run unless reports/final_lock_summary.md and configs/final_model_lock.yaml exist and the user passes `--i-confirm-final-test` (Prompt 06 Stage B only).
   - `artifacts`: selected files from models/ and reports/ for later phases (explicit list argument).
   Add tests (tests/test_packaging.py): no secrets/raw data in any package, `dev-data` contains no test IDs or labels, manifests hash correctly, `test-only` refuses without the flag and lock files.
3. src/crc_analyst/kaggle_runtime.py and notebooks/kaggle/_runner_template.py: a thin runner that (a) prints and saves kaggle_env.json (Python version, platform, `pip freeze`, CPU count, memory, presence/absence of a GPU via nvidia-smi, installed numpy/scipy/pandas/scikit-learn/pyarrow versions, working directory, timestamps); (b) locates inputs under /kaggle/input/<dataset>/ (discover paths; do not hard-code slugs, take them from a config cell); (c) verifies every input file against its manifest sha256 and aborts on mismatch; (d) puts the code package on sys.path (unzip to /kaggle/working/code if needed) and runs one command; (e) writes ALL outputs to /kaggle/working/outputs/<phase>/ with outputs_manifest.json (sha256 of every file) and zips them; (f) never reads or writes secrets, never uses the network except an optional, logged `pip install` of explicitly listed packages (record exact versions installed).
4. docs/KAGGLE_RUNBOOK.md: exact human steps (verify current Kaggle UI wording): create private datasets (`crc-analyst-code`, `crc-analyst-data-<mode>`), keep datasets and notebooks PRIVATE, create a new notebook, add the datasets as inputs, choose the CPU accelerator (no GPU unless the phase says so), decide whether internet is needed (only for pip), run all cells, use "Save Version" so the executed notebook and logs are preserved, download the outputs zip, save the executed .ipynb under reports/kaggle_runs/<phase>/, then run the INGEST prompt. Include a checklist of what NOT to upload (raw files not needed; .env; tokens; the test partition during development). Include "if the session dies: re-run; all steps must be idempotent and seeded".
5. A smoke-test CLI `python -m crc_analyst.kaggle_runtime smoke` that only verifies inputs/hashes, imports numpy/scipy/pandas/sklearn/pyarrow, imports StratifiedGroupKFold, writes kaggle_env.json and a tiny outputs zip.
6. Run the packaging tests locally (they must not need scikit-learn); build the `code` and `full-processed` packages and report their sizes and hashes.
7. Update TASKS/MEMORY/DECISIONS/CHANGELOG.

## MODE: INGEST tasks
Input: the Kaggle smoke-test outputs zip placed at reports/kaggle_runs/K00/. Verify outputs_manifest.json hashes, check kaggle_env.json shows the scikit-learn version and CPU/GPU status, save it to reports/kaggle_runs/K00/kaggle_env.json, write the pinned inference requirements candidate (requirements-inference.txt) from the recorded versions, record in MEMORY.md, and report. No training.

## Acceptance criteria
Packaging tests pass; `dev-data` provably contains no test rows; runner and runbook exist; (INGEST) smoke test succeeded on Kaggle with imports and recorded versions.

## Stop conditions
Stop if packaging cannot guarantee exclusion of test rows or secrets; if the Kaggle smoke test cannot import scikit-learn's StratifiedGroupKFold; if any hash mismatches.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: scripts/package_for_kaggle.py, docs/KAGGLE_RUNBOOK.md, kaggle_env.json, packaging test output.
`````

---

## PROMPT 03-K — Splits and evaluation protocol on Kaggle (replaces Prompt 03 execution)

**Prerequisites:** 02-R1 passed and you wrote `AUDIT ACCEPTED`; K00 INGEST done. The base Prompt 03 content is unchanged in substance (grouping, strategy comparison, manifest, test lock, preprocessing design). Only execution moves to Kaggle.

`````markdown
# PROMPT 03-K — Participant/cohort-aware splits (Kaggle execution)
MODE: BUILD   (change to INGEST after you return the Kaggle outputs)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Base prompt
Open docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md and read "PROMPT 03" in full. Perform ALL of its tasks, tests, acceptance criteria and stop conditions, subject to the amendments below.

## Amendments
A1. Prerequisite check (do first): DECISIONS.md contains ACCEPTED D-005 and the user's AUDIT ACCEPTED entry; reports/cohort_class_distribution.csv exists at both granularities (study_accession and study_accession x country) from 02-R1. If not, STOP.
A2. Open design questions you MUST analyse with real numbers and present as options (do not decide silently): (i) the cohort unit for cohort-held-out evaluation (study accession vs accession x country vs workbook study name); (ii) the two single-class India cohorts (PRJNA397112 all healthy, PRJNA531273 all CRC): holding out "India" as a country would perfectly confound class with study, so AUC there measures batch, not disease; list what can be reported for them instead, and whether they should stay in training, with the bias trade-off; (iii) cohorts with severe class imbalance. Put the options and your recommendation in reports/evaluation_protocol.md, marked PROPOSED for Claude review.
A3. Participant grouping uses the composite key study_accession + "_" + individual_id (strings). If reports/near_duplicate_profiles.csv does not exist, the near-duplicate scan from 02-R1 item 11 is now part of THIS prompt (run on Kaggle; criterion defined before running; report only, merge only if a pair is clearly the same person and record it).
A4. Splits are generated ON KAGGLE with the `full-processed` package (this is the only phase besides Prompt 06 Stage B that sees all rows; it fits no model). The split manifest is the single source of truth afterwards: it is generated once, returned, committed (it is a reproducibility manifest), and NEVER regenerated in later phases. Later phases verify the manifest hash instead.
A5. Because scikit-learn may not import locally, the split code and tests run on Kaggle; local tests that do not need scikit-learn still run locally. Add a notebook runner `notebooks/kaggle/run_03_splits.py` using the K00 runner template that: verifies input hashes, runs the split generation, runs tests/test_splits.py via pytest, runs the generation twice and asserts identical manifest hashes, writes outputs (split_manifest.csv, split_diagnostics, evaluation.yaml draft, evaluation_protocol.md draft, near_duplicate output if applicable, test logs) to /kaggle/working/outputs/03/.
A6. The software test lock (reports/test_lock.json) is kept, but development also relies on physical separation: after INGEST, run `package_for_kaggle.py --mode dev-data` and verify that it contains no test rows.

## MODE: BUILD tasks
Implement the base Prompt 03 code and tests + A2–A6; build `code` and `full-processed` packages; write the exact Kaggle run steps for this phase to docs/KAGGLE_RUNBOOK.md (phase section). Do NOT generate the manifest locally unless scikit-learn imports locally (if it does, still use the Kaggle run as the authoritative one).

## MODE: INGEST tasks
Input: the Kaggle outputs zip in reports/kaggle_runs/03/. Verify outputs_manifest.json; copy split_manifest.csv, configs/evaluation.yaml, reports and diagnostics to the repo; verify manifest hash and determinism evidence (two identical runs); record kaggle_env.json; build the `dev-data` package and verify zero test rows; fill the test-lock file; update the docs.

## Acceptance criteria
Same as base Prompt 03, plus: manifest generated on Kaggle with determinism proven by two runs; dev-data package contains no test rows or labels; protocol lists the options for A2 with numbers.

## Stop conditions
Same as base Prompt 03, plus: Kaggle run fails any split test; manifest hash differs between the two runs; dev-data package leaks any test ID.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: reports/evaluation_protocol.md, configs/evaluation.yaml, split diagnostics, summary counts of the manifest per partition/class/cohort, Kaggle test log, kaggle_env.json.
`````

**CLAUDE REVIEW GATE:** no model training until I approve the protocol.

---

## PROMPT 04-K — Baseline Model A on Kaggle (CPU)

`````markdown
# PROMPT 04-K — Model A (microbiome only), executed on Kaggle
MODE: BUILD   (change to INGEST after you return the Kaggle outputs)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Base prompt
Read "PROMPT 04" in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md in full and perform ALL its tasks, tests, acceptance criteria and stop conditions, subject to these amendments.

## Amendments
A1. Prerequisite: Claude has approved the evaluation protocol; reports/split_manifest.csv is committed; the `dev-data` package exists and was verified to contain no test rows. Abundance-semantics sub-claims from 02-R1 are VERIFIED or the dependent transforms are skipped. The pseudocount scale must be justified from the eligible-set non-zero minimum recorded in 02-R1.
A2. CPU only (D-016). Fix n_jobs explicitly (record it), set thread-related environment variables if you can justify them, and record threadpool info in kaggle_env.json.
A3. The Kaggle notebook uses the `code` and `dev-data` packages. It never receives test rows. The loader in src/crc_analyst/models/data.py must still assert that no test partition exists in its input (belt and braces).
A4. Determinism: the training command runs TWICE in the notebook; the notebook asserts identical prediction hashes and identical selected configuration, and reports otherwise. Also run the label-permutation sanity test and the dummy baseline on the same folds.
A5. Outputs in /kaggle/working/outputs/04/: models/dev/model_a_dev.joblib, reports/dev/model_a_cv_metrics.csv, reports/dev/model_a_config.json (with sklearn/numpy/pandas versions, split-manifest hash, data hash, n_jobs, seed), out-of-fold predictions (de-identified), the executed notebook, test logs, kaggle_env.json, outputs_manifest.json.
A6. Because joblib files are version-sensitive, model_a_config.json must record the exact library versions, and a loading test must be run on Kaggle (reload the model, reproduce predictions).

## MODE: BUILD tasks
Implement training code, CLI, tests, the Kaggle runner `notebooks/kaggle/run_04_model_a.py`, and the `code` package; verify the `dev-data` package again; update docs/KAGGLE_RUNBOOK.md for this phase.

## MODE: INGEST tasks
Verify the outputs manifest and hashes, copy artifacts into models/dev/ and reports/dev/, save the executed notebook to reports/kaggle_runs/04/, run any local tests that do not need scikit-learn, mark the others "Kaggle-executed" with log paths, and confirm reports/test_lock.json shows no unlock event. Update MEMORY/TASKS/DECISIONS/CHANGELOG with real values only.

## Acceptance criteria
Base Prompt 04 criteria, executed on Kaggle with proof of determinism (two identical runs), no test rows ever present, library versions recorded, outputs hash-verified on ingest.

## Stop conditions
Base Prompt 04 stop conditions, plus: any test-partition ID appears in the Kaggle input; run-to-run difference; version information missing.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: reports/dev/model_a_cv_metrics.csv, model_a_config.json, permutation-test result, kaggle_env.json, determinism evidence.
`````

---

## PROMPT 05-K — Model B and optional comparator on Kaggle

`````markdown
# PROMPT 05-K — Model B and optional comparator, executed on Kaggle
MODE: BUILD   (change to INGEST after you return the Kaggle outputs)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Base prompt
Read "PROMPT 05" in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md and perform ALL its tasks, tests, acceptance criteria and stop conditions, subject to these amendments.

## Amendments
A1. Use the `dev-data` package only (no test rows). Same CPU, determinism (two identical runs) and logging rules as 04-K.
A2. Demographic eligibility must reflect the audited facts (verify with the corrected demographic_missingness.csv): PRJNA763023 (all age/gender/BMI missing) and PRJNA608088 (age and BMI missing, most gender missing) have whole-cohort missingness, and PRJNA447983 is partly missing. Imputing a whole missing cohort creates a cohort-identifying constant, so evaluate (i) complete-case restricted Model B vs Model A on the SAME restricted samples and folds, (ii) the demographics-only baseline, and (iii) a leave-cohort-out comparison, and apply the pre-stated selection rule from base Prompt 05. If demographics only help via cohort/missingness structure, Model B is NOT justified: keep Model A.
A3. Optional comparator: default is none. If you add one, prefer scikit-learn Random Forest on CPU. A GPU-capable library (XGBoost/LightGBM/cuML) is allowed only as a clearly separate, optional run with an explicit user decision recorded in DECISIONS.md (D-016), a pinned version, and a CPU rerun to confirm the result is not a GPU artefact; it must not replace Model A.
A4. Outputs in /kaggle/working/outputs/05/ with the same manifest/versions/notebook rules as 04-K.

## MODE: BUILD tasks / MODE: INGEST tasks
Same pattern as 04-K: BUILD writes code, tests, runner `notebooks/kaggle/run_05_model_b.py` and packages; INGEST verifies hashes, places files, records "Kaggle-executed" for scikit-learn-dependent tests, and writes reports/model_selection.md as PROPOSED.

## Acceptance criteria
Base Prompt 05 criteria plus: identical-fold proof; matched-sample comparison; no test rows on Kaggle; any GPU run flagged and CPU-confirmed.

## Stop conditions
Base Prompt 05 stop conditions, plus any test ID in the input or any GPU-only result without CPU confirmation.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: reports/model_selection.md, reports/dev/model_comparison.csv, cohort-effect findings, kaggle_env.json.
`````

---

## PROMPT 06-K — Calibration, lock, and locked final evaluation across two Kaggle runs

**Two Kaggle runs:** Stage A runs on `dev-data` (no test rows). Stage B runs only after you type the go-ahead, on the locked artifacts plus the `test-only` package.

`````markdown
# PROMPT 06-K — Calibration, threshold, lock (Stage A) and locked final evaluation (Stage B)
MODE: BUILD-A   (then INGEST-A; after the user types PROCEED TO FINAL TEST: BUILD-B, then INGEST-B)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Base prompt
Read "PROMPT 06" in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md in full. Perform ALL its tasks, tests, acceptance criteria and stop conditions, subject to these amendments. The MODE line says which stage you are in; do only that stage.

## Amendments
A1. Stage A (BUILD-A, then INGEST-A): run on Kaggle with `code` + `dev-data` only. Outputs: configs/final_model_lock.yaml, reports/final_lock_summary.md, the pipeline (+ calibrator) artifacts, calibration comparison, and their hashes. INGEST-A verifies hashes, makes the git tag `pre-final-test-lock` locally if git exists, and then STOPS. Do not build the `test-only` package in Stage A.
A2. Stage B starts only when the user types exactly: PROCEED TO FINAL TEST. BUILD-B first verifies that the lock file hash equals the Stage A record and that the repository is unchanged since the tag, then runs `package_for_kaggle.py --mode test-only --i-confirm-final-test`, and builds an `artifacts` package containing exactly the locked pipeline/calibrator, configs/final_model_lock.yaml and the evaluation script. The user uploads both as private Kaggle datasets and runs the Stage B notebook once.
A3. The Stage B notebook: verifies hashes of every input against the manifests (including the locked model), calls unlock(reason=...) exactly once, evaluates ONLY with the locked choices, writes metrics, de-identified predictions, figures and the final evaluation report, and records the unlock event. It must not refit, re-tune or change anything. If the notebook is re-run, a second unlock must be logged and disclosed, and the report must state that the test set was run more than once.
A4. INGEST-B: verify hashes, copy outputs to models/final/ and reports/, update MODEL_CARD.md with ONLY measured values, save the executed notebook under reports/kaggle_runs/06B/, verify the single unlock entry, and complete the base Prompt 06 deliverables (artifact_manifest.json, feature_schema.json, final_metrics.json).
A5. The deployed model is exactly the artifact evaluated in Stage B, together with kaggle_env.json library versions; no refit after seeing test results.

## Acceptance criteria
Base Prompt 06 criteria plus: Stage A never saw test rows; the lock hash chain is intact across Kaggle and local; exactly one unlock event; library versions recorded for inference.

## Stop conditions
Base Prompt 06 stop conditions plus: any test row on Kaggle before Stage B; lock hash mismatch; more than one unlock without disclosure; user phrase not typed.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: (after Stage A) reports/final_lock_summary.md, configs/final_model_lock.yaml; (after Stage B) reports/final_metrics.json, final_evaluation_report.md, artifact_manifest.json, executed notebooks, kaggle_env.json.
`````

---

## PROMPT 07-K — XAI computed on Kaggle (amends Prompt 07)

`````markdown
# PROMPT 07-K — Explanations and model-evidence artifacts (Kaggle-executed where scikit-learn is needed)
MODE: BUILD   (change to INGEST after you return the Kaggle outputs)

## Standing rules (apply to this prompt)
- Read IN FULL before any work (they are not auto-loaded): AGENTS.md, PRD.md, DESIGN.md, ARCHITECTURE.md, RULES.md, MEMORY.md, DECISIONS.md, TASKS.md, docs/source/CRC_Analyst_Kaggle_Addendum.md, and the base prompt named below in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md. This prompt's amendments override the base prompt where they conflict.
- You (Antigravity) build, package, ingest and verify. You do NOT train models. Training/evaluation runs on Kaggle, executed by the user. Never claim a Kaggle result exists until the user has returned the real outputs and you have verified their hashes. Label every item Executed locally / Executed on Kaggle (log path) / Not executed.
- Kaggle rules: CPU session by default (GPU only per D-016); datasets and notebooks stay PRIVATE; no secrets, API tokens, .env, or raw files in any package or notebook; internet only for an explicitly listed pip install whose exact versions are recorded; do not assume Kaggle limits (check the current UI/docs); all runs seeded and idempotent.
- Test-set separation: development phases receive packages with NO test rows. The test partition goes to Kaggle only in Prompt 06 Stage B.
- Reproducibility: every Kaggle run returns kaggle_env.json, the executed notebook, and outputs_manifest.json (sha256 per file). On ingest verify every hash before using any file. A file failing verification is never used.
- Same scientific rules as the base pack: no leakage, no fabricated metrics or citations, research prototype only, never commit raw data or secrets, update MEMORY/TASKS/DECISIONS/CHANGELOG with real results after execution/ingest, local git checkpoint (no push), binding stop conditions.

## Base prompt
Read "PROMPT 07" in docs/source/CRC_Analyst_Antigravity_Prompt_Pack.md and perform ALL its tasks, tests, acceptance criteria and stop conditions, subject to these amendments.

## Amendments
A1. Explanation code that needs the fitted scikit-learn pipeline (logit reconstruction, fidelity tests, example explanations) runs on Kaggle with the `artifacts` package (final model + feature schema + annotations) and the de-identified held-out example rows already produced in Stage B. No new test-set model decisions are made.
A2. If SHAP or permutation importance is used, compute permutation importance on development/validation data only (use `dev-data`), never on the final test; SHAP only if verified correct for the estimator.
A3. Outputs in /kaggle/working/outputs/07/: explanation module outputs, schema validation results, example explanation JSONs, reports/model_evidence/ files, fidelity test logs, outputs_manifest.json. INGEST copies them and verifies hashes. The source code of the explanation module is built locally in BUILD mode and tested locally only where possible.
A4. Record the logit-reconstruction tolerance and the maximum observed error from the Kaggle run.

## Final handoff (print at the end AND save to reports/handoffs/<prompt-number>_<mode>_handoff.md)
Phase and MODE:
Commands executed locally and exit status:
Kaggle runs referenced (executed notebook path, hash-verified yes/no):
Files created/changed:
Observed results (not estimates):
Tests passed/failed (local vs Kaggle-executed):
Gate status (pass/fail per acceptance criterion):
Unresolved issues / blockers:
Decisions requiring review:
Executed vs not executed:
Next step (and what the user must do on Kaggle, if anything):
Artifacts to send Claude: schema.py, example explanation JSONs, reports/model_evidence/index.json, fidelity test log.
`````

---

## Patches to later prompts (append these paragraphs when you run them)

**Prompt 08 (inference) — environment and portability.** Add to the pasted prompt: *"Read docs/source/CRC_Analyst_Kaggle_Addendum.md. The model was trained on Kaggle. (1) Pin the inference environment to the library versions in kaggle_env.json (requirements-inference.txt) and make the model loader refuse to load, or warn loudly, when the installed scikit-learn/numpy versions differ from the recorded ones. (2) Because the local machine may not import scikit-learn, implement the OPTIONAL portable export (D-017): a script that exports the logistic-regression pipeline to a JSON/NPZ file (ordered feature IDs, prevalence-filter mask, transform parameters, scaler mean/scale, coefficients, intercept, calibrator parameters, threshold, abstention band), a numpy/pandas-only predictor that reads it, and an equivalence test that runs ON KAGGLE and asserts the portable predictor reproduces the scikit-learn predictions and logits on the development and held-out example rows within a recorded tolerance. Use the portable predictor in the app only if the equivalence test passed and D-017 is ACCEPTED. If the model is not a linear model, skip the export and require an environment with scikit-learn."*

**Prompt 13 (UI) — demo samples.** Held-out demo profiles come from the Stage B de-identified outputs; do not re-run Kaggle for them.

**Prompt 14 (E2E) — reproducibility.** Add: *"Verify that every training artifact has a Kaggle run record (executed notebook, kaggle_env.json, outputs_manifest.json) under reports/kaggle_runs/, that hashes in artifact_manifest.json match, that the split manifest hash is unchanged since Prompt 03, and that the app environment matches requirements-inference.txt. Document how a reviewer can rerun any phase on Kaggle from the packages."*

**Prompt 15 (submission) — provenance.** Add: *"State in README, MODEL_CARD and the pitch that training ran on Kaggle (CPU unless a GPU run was explicitly recorded), with the recorded library versions, and distinguish Kaggle-executed tests from locally executed ones."*

---

## Quick reference: order of work

| Step | Where | What |
|---|---|---|
| 02-R1 (items 1–9) | Antigravity | Corrections and D-005 accepted |
| You write `AUDIT ACCEPTED` after Claude's review | — | — |
| K00 BUILD → Kaggle smoke test → K00 INGEST | Antigravity / Kaggle | Packaging, runner, environment proof |
| 03-K BUILD → Kaggle → 03-K INGEST | Antigravity / Kaggle | Splits, protocol (Claude review gate) |
| 04-K, 05-K | same pattern | Model A, Model B (dev-data only) |
| 06-K Stage A → lock → you type the phrase → Stage B | same pattern | Calibration and locked final test |
| 07-K → 08 (+ patch) → 09–15 | mostly Antigravity | Explanations, inference, product, submission |

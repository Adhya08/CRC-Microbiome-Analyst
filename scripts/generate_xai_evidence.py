"""Generate Model Evidence artifacts and example explanation JSONs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from crc_analyst.config import REPO_ROOT
from crc_analyst.xai.explainer import ModelExplainer


def main():
    print("=== Generating Prompt 07-K Model Evidence & Example Explanations ===")
    explainer = ModelExplainer()

    # 1. Export Model Evidence Artifacts
    evidence_dir = REPO_ROOT / "reports" / "model_evidence"
    explainer.export_model_evidence(evidence_dir)

    # 2. Generate 3 Example Explanations from de-identified held-out samples
    examples_dir = REPO_ROOT / "reports" / "examples"
    examples_dir.mkdir(parents=True, exist_ok=True)

    table = pq.read_table(REPO_ROOT / "data" / "processed" / "analysis_matrix.parquet")
    cols = [c for c in table.column_names if c.lower().startswith("msp_")]
    meta_df = pd.read_csv(REPO_ROOT / "data" / "processed" / "sample_metadata.csv")
    split_df = pd.read_csv(REPO_ROOT / "reports" / "split_manifest.csv")

    test_ids = list(split_df[split_df["partition"] == "test"]["sample_id"])

    # Pick 1 CRC sample, 1 Control sample, and 1 borderline/inconclusive sample
    pred_df = pd.read_csv(REPO_ROOT / "reports" / "final_predictions_deidentified.csv")

    # Select 3 representative samples
    sample_indices = [0, 50, 100]

    sample_id_col = "sample_id" if "sample_id" in table.column_names else "sample"
    all_samples = table.column(sample_id_col).to_pylist()
    sample_to_idx = {s: i for i, s in enumerate(all_samples)}

    for k, s_id in enumerate(test_ids[:3]):
        r_idx = sample_to_idx[s_id]
        row_df = table.select(cols).take([r_idx]).to_pandas()
        expl = explainer.explain_sample(row_df, sample_id=f"test_patient_{k+1}")

        ex_file = examples_dir / f"explanation_example_{k+1}.json"
        with open(ex_file, "w", encoding="utf-8") as f:
            json.dump(expl.to_dict(), f, indent=2)
        print(f"Landed example explanation: {ex_file} (decision: {expl.decision}, prob: {expl.calibrated_probability})")

    print("=== XAI Evidence Generation Complete ===")


if __name__ == "__main__":
    main()

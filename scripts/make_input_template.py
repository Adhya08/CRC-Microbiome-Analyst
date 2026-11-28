"""Script to generate a standardized CSV template containing all 2,543 required MSP features."""

import argparse
import json
from pathlib import Path
import pandas as pd


def generate_template(schema_path: Path, output_path: Path, sample_id: str = "SAMPLE_TEMPLATE_001") -> None:
    if not schema_path.exists():
        raise FileNotFoundError(f"Feature schema not found at {schema_path}")
    
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)
    
    features = schema.get("ordered_features", [])
    if not features:
        raise ValueError("No 'ordered_features' list found in schema")
    
    # Create a template row with sample_id and 0.0 for all features
    data = {"sample_id": [sample_id]}
    for feat in features:
        data[feat] = [0.0]
    
    df = pd.DataFrame(data)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated template with {len(features)} features: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Microbiome Input CSV Template")
    parser.add_argument("--schema", type=Path, default=Path("models/final/feature_schema.json"))
    parser.add_argument("--output", type=Path, default=Path("data/template_microbiome_profile.csv"))
    parser.add_argument("--sample-id", type=str, default="SAMPLE_TEMPLATE_001")
    args = parser.parse_args()
    
    generate_template(args.schema, args.output, args.sample_id)


if __name__ == "__main__":
    main()

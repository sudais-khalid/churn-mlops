"""Retrain the model when the last drift report asked for it.

Usage:
    python -m monitoring.retrain
"""
import json

import pandas as pd

from pipelines.training_flow import training_pipeline
from src.common import load_params


def main() -> None:
    with open("reports/drift.json", encoding="utf-8") as f:
        drift = json.load(f)

    if not drift["retrain"]:
        print("No significant drift. The current model stays in production.")
        return

    # Add the new labelled batch to the training data, then rerun the pipeline.
    raw_path = load_params()["data"]["raw_path"]
    old, new = pd.read_csv(raw_path), pd.read_csv(drift["batch"])
    combined = pd.concat([old, new], ignore_index=True)
    combined.to_csv(raw_path, index=False)
    print(f"Training data now has {len(combined)} rows. Starting the pipeline...")

    metrics = training_pipeline(raw_path)
    print(f"New model trained: {metrics}")
    print("Next: dvc add / dvc push the new data, run src.register and redeploy.")


if __name__ == "__main__":
    main()

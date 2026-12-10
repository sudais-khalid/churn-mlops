"""The training pipeline as a Prefect flow.

Run it with:
    python -m pipelines.training_flow
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from prefect import flow, task

from src import prepare
from src.common import load_params
from src.train import train_model
from src.validate import validate_dataframe


@task(retries=2, retry_delay_seconds=5)
def ingest(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"Loaded {len(df)} rows from {path}")
    return df


@task
def validate(df: pd.DataFrame) -> dict:
    summary = validate_dataframe(df)
    if not summary["success"]:
        raise ValueError(f"Data contract failed: {summary['failures']}")
    print(f"Data contract passed ({summary['checks']} checks)")
    return summary


@task
def split(path: str) -> None:
    prepare.main(path)


@task
def train() -> dict:
    run_id, metrics, pipe = train_model(run_name="prefect-pipeline",
                                        tags={"stage": "pipeline"})
    Path("models").mkdir(exist_ok=True)
    joblib.dump(pipe, "models/model.pkl")
    with open("reports/metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print(f"Run {run_id}: {metrics}")
    return metrics


@task
def quality_gate(metrics: dict) -> None:
    min_f1 = load_params()["quality_gate"]["min_f1"]
    if metrics["f1"] < min_f1:
        raise ValueError(f"f1={metrics['f1']} is below the gate of {min_f1}")
    print(f"Quality gate passed: f1={metrics['f1']}")


@flow(name="churn-training-pipeline", log_prints=True)
def training_pipeline(data_path: str = "data/raw/churn.csv") -> dict:
    df = ingest(data_path)
    validate(df)
    split(data_path)
    metrics = train()
    quality_gate(metrics)
    return metrics


if __name__ == "__main__":
    training_pipeline()

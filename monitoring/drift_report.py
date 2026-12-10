"""Compare a new batch of data with the training data and report drift.

Usage:
    python -m monitoring.drift_report data/incoming/batch_drifted.csv
"""
import json
import sys
from pathlib import Path

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

from src.common import FEATURES, load_params


def drift_summary(reference: pd.DataFrame, current: pd.DataFrame,
                  html_path: str | None = None) -> dict:
    report = Report([DataDriftPreset()])
    result = report.run(current_data=current[FEATURES],
                        reference_data=reference[FEATURES])
    if html_path:
        result.save_html(html_path)

    drifted_columns = []
    share = 0.0
    for metric in result.dict()["metrics"]:
        cfg, value = metric["config"], metric["value"]
        if cfg["type"].endswith("DriftedColumnsCount"):
            share = float(value["share"])
        elif cfg["type"].endswith("ValueDrift"):
            # p-value tests drift when the value is small,
            # distance measures drift when the value is large
            if "p_value" in cfg["method"]:
                drifted = value < cfg["threshold"]
            else:
                drifted = value >= cfg["threshold"]
            if drifted:
                drifted_columns.append(cfg["column"])
    return {"drift_share": round(share, 3), "drifted_columns": drifted_columns}


def main() -> None:
    default = "data/incoming/batch_drifted.csv"
    current_path = sys.argv[1] if len(sys.argv) > 1 else default
    threshold = load_params()["monitoring"]["drift_share_threshold"]

    reference = pd.read_csv("data/processed/train.csv")
    current = pd.read_csv(current_path)

    Path("reports").mkdir(exist_ok=True)
    summary = drift_summary(reference, current, "reports/drift_report.html")
    summary["threshold"] = threshold
    summary["retrain"] = summary["drift_share"] >= threshold
    summary["batch"] = current_path
    with open("reports/drift.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Drifted columns: {summary['drifted_columns']}")
    print(f"Drift share: {summary['drift_share']:.0%} (threshold {threshold:.0%})")
    print("Decision:", "RETRAIN" if summary["retrain"] else "no action needed")
    print("Full report: reports/drift_report.html")


if __name__ == "__main__":
    main()

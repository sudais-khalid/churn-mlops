"""Train the churn model and log everything to MLflow."""
import json
import os
import warnings
from pathlib import Path

os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.common import CATEGORICAL, FEATURES, NUMERIC, TARGET, load_params

warnings.filterwarnings("ignore", message=".*Inferred schema contains integer.*")

# MLflow saves scikit-learn models in the safe skops format. Tree-based models
# need their tree type listed as trusted, because we created the file ourselves.
TRUSTED_TYPES = ["sklearn.tree._tree.Tree"]


def build_pipeline(cfg: dict) -> Pipeline:
    """Preprocessing and model in one object, so serving uses the same steps."""
    preprocess = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC),
    ])
    if cfg["model"] == "logistic_regression":
        model = LogisticRegression(max_iter=1000, class_weight="balanced")
    else:
        model = RandomForestClassifier(
            n_estimators=cfg["n_estimators"],
            max_depth=cfg["max_depth"],
            min_samples_leaf=cfg["min_samples_leaf"],
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        )
    return Pipeline([("preprocess", preprocess), ("model", model)])


def evaluate(pipe: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict:
    pred = pipe.predict(X)
    proba = pipe.predict_proba(X)[:, 1]
    return {
        "accuracy": round(accuracy_score(y, pred), 4),
        "precision": round(precision_score(y, pred), 4),
        "recall": round(recall_score(y, pred), 4),
        "f1": round(f1_score(y, pred), 4),
        "roc_auc": round(roc_auc_score(y, proba), 4),
    }


def train_model(train_cfg: dict | None = None, run_name: str | None = None,
                tags: dict | None = None):
    params = load_params()
    cfg = {**params["train"], **(train_cfg or {})}

    train = pd.read_csv("data/processed/train.csv")
    test = pd.read_csv("data/processed/test.csv")
    X_train, y_train = train[FEATURES], train[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    mlflow.set_tracking_uri(params["mlflow"]["tracking_uri"])
    mlflow.set_experiment(params["mlflow"]["experiment"])

    with mlflow.start_run(run_name=run_name) as run:
        pipe = build_pipeline(cfg)
        pipe.fit(X_train, y_train)
        metrics = evaluate(pipe, X_test, y_test)

        mlflow.log_params(cfg)
        mlflow.log_param("train_rows", len(train))
        mlflow.log_metrics(metrics)
        mlflow.set_tags(tags or {})
        info = mlflow.sklearn.log_model(
            pipe, name="model", input_example=X_test.head(3),
            skops_trusted_types=TRUSTED_TYPES)
        mlflow.set_tag("model_uri", info.model_uri)   # used by src/register.py

    return run.info.run_id, metrics, pipe


def main() -> None:
    run_id, metrics, pipe = train_model(run_name="dvc-pipeline")

    Path("models").mkdir(exist_ok=True)
    joblib.dump(pipe, "models/model.pkl")
    Path("reports").mkdir(exist_ok=True)
    with open("reports/metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"MLflow run: {run_id}")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

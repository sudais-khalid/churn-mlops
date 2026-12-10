"""Register the best MLflow run and mark it as the champion model.

The champion is also exported to models/model.pkl, which is the file
the API and the Docker image use.
"""
import joblib
import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

from src.common import load_params


def main() -> None:
    cfg = load_params()["mlflow"]
    mlflow.set_tracking_uri(cfg["tracking_uri"])
    client = MlflowClient()

    # 1. Find the run with the highest F1 score
    best = mlflow.search_runs(
        experiment_names=[cfg["experiment"]],
        order_by=["metrics.f1 DESC"],
        max_results=1,
    ).iloc[0]
    run_id = best["run_id"]
    print(f"Best run {run_id} with f1={best['metrics.f1']:.4f}")

    # 2. Register the model logged by that run as a new version
    version = mlflow.register_model(best["tags.model_uri"], cfg["model_name"])

    # 3. Point the 'champion' alias at this version
    client.set_registered_model_alias(cfg["model_name"], "champion", version.version)
    client.set_model_version_tag(cfg["model_name"], version.version,
                                 "validated_by", "workshop")
    print(f"Registered {cfg['model_name']} version {version.version} as @champion")

    # 4. Export the champion for serving
    model = mlflow.sklearn.load_model(f"models:/{cfg['model_name']}@champion")
    joblib.dump(model, "models/model.pkl")
    print("Saved champion model to models/model.pkl")


if __name__ == "__main__":
    main()

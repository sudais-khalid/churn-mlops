"""Try several model settings and log each one as an MLflow run."""
from itertools import product

from src.train import train_model

GRID = {
    "n_estimators": [100, 300],
    "max_depth": [4, 8, 12],
}


def main() -> None:
    results = []

    # A simple baseline first
    run_id, m, _ = train_model({"model": "logistic_regression"},
                               run_name="logreg-baseline", tags={"stage": "tuning"})
    results.append(("logistic_regression", m["f1"], run_id))

    for n, depth in product(GRID["n_estimators"], GRID["max_depth"]):
        cfg = {"model": "random_forest", "n_estimators": n, "max_depth": depth}
        run_id, m, _ = train_model(cfg, run_name=f"rf-n{n}-d{depth}",
                                   tags={"stage": "tuning"})
        results.append((f"rf n={n} depth={depth}", m["f1"], run_id))
        print(f"rf n={n:<3} depth={depth:<2}  f1={m['f1']:.4f}")

    best = max(results, key=lambda r: r[1])
    print(f"\nBest: {best[0]} with f1={best[1]:.4f} (run {best[2]})")


if __name__ == "__main__":
    main()

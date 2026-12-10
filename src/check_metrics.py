"""Quality gate: fail the CI pipeline if the model is not good enough."""
import json
import sys

from src.common import load_params


def main() -> None:
    min_f1 = load_params()["quality_gate"]["min_f1"]
    with open("reports/metrics.json", encoding="utf-8") as f:
        f1 = json.load(f)["f1"]

    if f1 < min_f1:
        print(f"Quality gate FAILED: f1={f1:.4f} is below {min_f1}")
        sys.exit(1)
    print(f"Quality gate passed: f1={f1:.4f} (minimum {min_f1})")


if __name__ == "__main__":
    main()

"""Validate a CSV file against the data contract using Great Expectations.

Usage:
    python -m src.validate data/raw/churn.csv
Exit code 0 means the data passed; exit code 1 stops the pipeline.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("GX_ANALYTICS_ENABLED", "False")

import great_expectations as gx  # noqa: E402
import great_expectations.expectations as gxe  # noqa: E402
from great_expectations.data_context.types.base import ProgressBarsConfig  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

CONTRACT = "contracts/churn_contract.yaml"
TYPE_NAMES = {
    "int": ["int64", "int32", "Int64"],
    "float": ["float64", "float32", "int64"],
    "str": ["object", "str", "string", "StringDtype"],
}


def load_contract(path: str = CONTRACT) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_expectations(contract: dict) -> list:
    """Turn each rule of the contract into a Great Expectations expectation."""
    columns = contract["columns"]
    exps = [gxe.ExpectTableColumnsToMatchSet(column_set=list(columns),
                                             exact_match=True)]
    for col, rule in columns.items():
        exps.append(gxe.ExpectColumnValuesToBeInTypeList(
            column=col, type_list=TYPE_NAMES[rule["type"]]))
        if not rule.get("nullable", True):
            exps.append(gxe.ExpectColumnValuesToNotBeNull(column=col))
        if rule.get("unique"):
            exps.append(gxe.ExpectColumnValuesToBeUnique(column=col))
        if "allowed" in rule:
            exps.append(gxe.ExpectColumnValuesToBeInSet(
                column=col, value_set=rule["allowed"]))
        if "min" in rule or "max" in rule:
            exps.append(gxe.ExpectColumnValuesToBeBetween(
                column=col, min_value=rule.get("min"), max_value=rule.get("max")))
    return exps


def validate_dataframe(df: pd.DataFrame, contract_path: str = CONTRACT) -> dict:
    contract = load_contract(contract_path)
    context = gx.get_context(mode="ephemeral")
    context.variables.progress_bars = ProgressBarsConfig(globally=False)
    batch = (
        context.data_sources.add_pandas("pandas")
        .add_dataframe_asset(name="churn")
        .add_batch_definition_whole_dataframe("whole")
        .get_batch(batch_parameters={"dataframe": df})
    )
    suite = gx.ExpectationSuite(name=contract["name"])
    for exp in build_expectations(contract):
        suite.add_expectation(exp)

    result = batch.validate(suite)
    failures = []
    for r in result.results:
        if not r.success:
            cfg = r.expectation_config
            failures.append({
                "expectation": cfg.type,
                "column": cfg.kwargs.get("column"),
                "unexpected_count": r.result.get("unexpected_count"),
            })
    return {
        "contract": contract["name"],
        "rows": len(df),
        "checks": len(result.results),
        "success": bool(result.success),
        "failures": failures,
    }


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "data/raw/churn.csv"
    summary = validate_dataframe(pd.read_csv(path))
    Path("reports").mkdir(exist_ok=True)
    with open("reports/validation.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    status = "PASSED" if summary["success"] else "FAILED"
    print(f"Data contract {status}: "
          f"{summary['checks']} checks on {summary['rows']} rows")
    for fail in summary["failures"]:
        print(f"  - {fail['column']}: {fail['expectation']} "
              f"({fail['unexpected_count']} bad values)")
    sys.exit(0 if summary["success"] else 1)


if __name__ == "__main__":
    main()

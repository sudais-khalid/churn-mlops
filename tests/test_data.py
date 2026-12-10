"""Tests for the data generator and the data contract."""
from src.make_dataset import break_data, generate
from src.validate import validate_dataframe


def test_generated_data_has_expected_columns():
    df = generate(rows=200)
    assert len(df) == 200
    assert "churn" in df.columns
    assert df["churn"].isin([0, 1]).all()


def test_clean_data_passes_contract():
    summary = validate_dataframe(generate(rows=500))
    assert summary["success"], summary["failures"]


def test_broken_data_fails_contract():
    summary = validate_dataframe(break_data(generate(rows=500)))
    assert not summary["success"]
    failed_columns = {f["column"] for f in summary["failures"]}
    assert {"tenure_months", "contract", "monthly_charges"} <= failed_columns

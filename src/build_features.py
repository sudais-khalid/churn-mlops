"""Write the customer features to a parquet file for Feast."""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

COLUMNS = ["customer_id", "tenure_months", "monthly_charges",
           "total_charges", "support_calls", "contract"]


def main() -> None:
    df = pd.read_csv("data/raw/churn.csv")[COLUMNS]
    # Feast needs to know when each feature value was true.
    df["event_timestamp"] = datetime.now(timezone.utc)

    out = Path("feature_repo/data")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "customer_features.parquet"
    df.to_parquet(path, index=False)
    print(f"Wrote features for {len(df)} customers to {path}")


if __name__ == "__main__":
    main()

"""Read features back from Feast for training (offline) and serving (online)."""
from datetime import datetime, timezone

import pandas as pd
from feast import FeatureStore

FEATURES = [
    "customer_features:tenure_months",
    "customer_features:monthly_charges",
    "customer_features:support_calls",
    "customer_features:contract",
]


def main() -> None:
    store = FeatureStore(repo_path="feature_repo")

    # Offline: a point-in-time correct table for training
    entity_df = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "event_timestamp": [datetime.now(timezone.utc)] * 3,
    })
    training_df = store.get_historical_features(
        entity_df=entity_df, features=FEATURES).to_df()
    print("Offline features for training:")
    print(training_df.drop(columns="event_timestamp").to_string(index=False))

    # Online: low-latency lookup for one customer at prediction time
    online = store.get_online_features(features=FEATURES,
                                       entity_rows=[{"customer_id": 1}]).to_dict()
    print("\nOnline features for customer 1:")
    for name, values in online.items():
        print(f"  {name}: {values[0]}")


if __name__ == "__main__":
    main()

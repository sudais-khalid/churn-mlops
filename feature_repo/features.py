"""Feature definitions for the Feast feature store."""
from datetime import timedelta
from pathlib import Path

from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float64, Int64, String

# The entity is the "thing" the features describe: one customer.
customer = Entity(name="customer", join_keys=["customer_id"])

# Where the feature values come from (an offline parquet file).
# The full path is built from this file's location, so Feast finds the
# file whichever folder a command is run from.
PARQUET = Path(__file__).resolve().parent / "data" / "customer_features.parquet"

customer_source = FileSource(
    name="customer_source",
    path=str(PARQUET),
    timestamp_field="event_timestamp",
)

# A group of features that belong together and share one source.
customer_features = FeatureView(
    name="customer_features",
    entities=[customer],
    ttl=timedelta(days=365),
    schema=[
        Field(name="tenure_months", dtype=Int64),
        Field(name="monthly_charges", dtype=Float64),
        Field(name="total_charges", dtype=Float64),
        Field(name="support_calls", dtype=Int64),
        Field(name="contract", dtype=String),
    ],
    source=customer_source,
    online=True,
)

"""Split the raw data into a training set and a test set."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from src.common import TARGET, load_params


def main(raw_path: str | None = None) -> None:
    params = load_params()["data"]
    df = pd.read_csv(raw_path or params["raw_path"])

    train, test = train_test_split(
        df,
        test_size=params["test_size"],
        random_state=params["random_state"],
        stratify=df[TARGET],
    )
    out = Path("data/processed")
    out.mkdir(parents=True, exist_ok=True)
    train.to_csv(out / "train.csv", index=False)
    test.to_csv(out / "test.csv", index=False)
    print(f"Train rows: {len(train)}, test rows: {len(test)}")


if __name__ == "__main__":
    main()

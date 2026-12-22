"""Load and show a first overview of the raw sales CSV."""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_FILE = PROJECT_ROOT / "dataset" / "sales.csv"


def load_sales_data(file_path: str | Path = DEFAULT_DATA_FILE) -> pd.DataFrame:
    """Read the sales CSV and return it as a Pandas DataFrame."""
    data_path = Path(file_path)
    if not data_path.is_file():
        raise FileNotFoundError("Sales CSV was not found: {}".format(data_path))

    return pd.read_csv(data_path)


def show_data_overview(sales_data: pd.DataFrame) -> None:
    """Print common first checks for a newly loaded dataset."""
    print("First five rows:")
    print(sales_data.head())

    print("\nLast five rows:")
    print(sales_data.tail())

    print("\nDataset shape (rows, columns):")
    print(sales_data.shape)

    print("\nColumn types and non-missing values:")
    sales_data.info()

    print("\nNumeric column summary:")
    print(sales_data.describe())


def main() -> None:
    """Load the raw sales file and display its overview."""
    sales_data = load_sales_data()
    show_data_overview(sales_data)


if __name__ == "__main__":
    main()

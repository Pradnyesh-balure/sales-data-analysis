"""Calculate revenue, cost, profit, margin, month, and year for each sale."""

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANED_DATA_FILE = PROJECT_ROOT / "dataset" / "sales_cleaned.csv"
ENRICHED_DATA_FILE = PROJECT_ROOT / "dataset" / "sales_enriched.csv"


def add_sales_features(cleaned_data: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of the cleaned data with calculated sales columns."""
    sales_data = cleaned_data.copy()
    sales_data["Order_Date"] = pd.to_datetime(sales_data["Order_Date"], errors="raise")

    sales_data["Revenue"] = sales_data["Quantity"] * sales_data["Unit_Price"]
    sales_data["Total_Cost"] = sales_data["Quantity"] * sales_data["Unit_Cost"]
    sales_data["Profit"] = sales_data["Revenue"] - sales_data["Total_Cost"]

    revenue_values = sales_data["Revenue"].to_numpy(dtype=float)
    profit_values = sales_data["Profit"].to_numpy(dtype=float)
    profit_margin_values = np.zeros_like(revenue_values)
    np.divide(
        profit_values * 100,
        revenue_values,
        out=profit_margin_values,
        where=revenue_values != 0,
    )
    sales_data["Profit_Margin"] = profit_margin_values

    sales_data["Month"] = sales_data["Order_Date"].dt.month
    sales_data["Year"] = sales_data["Order_Date"].dt.year
    return sales_data


def main() -> None:
    """Load cleaned sales, calculate features, and save the enriched CSV."""
    if not CLEANED_DATA_FILE.is_file():
        raise FileNotFoundError(
            "Cleaned sales CSV was not found. Run Phase 4 first: {}".format(
                CLEANED_DATA_FILE
            )
        )

    cleaned_data = pd.read_csv(CLEANED_DATA_FILE)
    enriched_data = add_sales_features(cleaned_data)
    enriched_data.to_csv(
        ENRICHED_DATA_FILE, index=False, date_format="%Y-%m-%d"
    )

    print("Enriched sales saved to: {}".format(ENRICHED_DATA_FILE))
    print("Rows and columns: {}".format(enriched_data.shape))
    print("Example calculated columns:")
    print(
        enriched_data[
            [
                "Order_ID",
                "Revenue",
                "Total_Cost",
                "Profit",
                "Profit_Margin",
                "Month",
                "Year",
            ]
        ].head()
    )


if __name__ == "__main__":
    main()

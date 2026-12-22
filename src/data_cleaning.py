"""Check data quality and save a cleaned copy of the sales CSV."""

from pathlib import Path

import pandas as pd

from src.data_loader import load_sales_data


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANED_DATA_FILE = PROJECT_ROOT / "dataset" / "sales_cleaned.csv"


def inspect_data_quality(sales_data: pd.DataFrame) -> dict[str, int]:
    """Count missing, duplicate, invalid, and inconsistent data."""
    missing_counts = sales_data.isna().sum()
    print("Missing values by column:")
    print(missing_counts[missing_counts > 0])
    print("Exact duplicate rows: {}".format(sales_data.duplicated().sum()))

    parsed_dates = pd.to_datetime(sales_data["Order_Date"], errors="coerce")
    numeric_columns = ["Quantity", "Unit_Price", "Unit_Cost"]
    numeric_data = sales_data[numeric_columns].apply(pd.to_numeric, errors="coerce")
    invalid_numeric_counts = {
        column: int((sales_data[column].notna() & numeric_data[column].isna()).sum())
        for column in numeric_columns
    }

    known_city_rows = sales_data.dropna(subset=["City", "Region"])
    known_city_rows = known_city_rows[known_city_rows["City"] != "Unknown"]
    city_region_counts = known_city_rows.groupby("City")["Region"].nunique()
    product_category_counts = (
        sales_data.dropna(subset=["Product", "Category"])
        .groupby("Product")["Category"]
        .nunique()
    )

    return {
        "missing_values": int(missing_counts.sum()),
        "duplicate_rows": int(sales_data.duplicated().sum()),
        "invalid_dates": int(parsed_dates.isna().sum()),
        "invalid_quantity_values": invalid_numeric_counts["Quantity"],
        "invalid_price_values": invalid_numeric_counts["Unit_Price"],
        "invalid_cost_values": invalid_numeric_counts["Unit_Cost"],
        "non_positive_quantities": int((numeric_data["Quantity"] <= 0).sum()),
        "non_positive_prices": int((numeric_data["Unit_Price"] <= 0).sum()),
        "negative_costs": int((numeric_data["Unit_Cost"] < 0).sum()),
        "city_region_conflicts": int((city_region_counts > 1).sum()),
        "product_category_conflicts": int((product_category_counts > 1).sum()),
    }


def clean_sales_data(
    raw_data: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean a copy of the raw data without changing the original DataFrame."""
    cleaned_data = raw_data.copy()

    for column in cleaned_data.select_dtypes(include="object").columns:
        cleaned_data[column] = cleaned_data[column].str.strip()
        cleaned_data[column] = cleaned_data[column].replace("", pd.NA)

    duplicate_count = int(cleaned_data.duplicated().sum())
    cleaned_data = cleaned_data.drop_duplicates().copy()

    cleaned_data["Order_Date"] = pd.to_datetime(
        cleaned_data["Order_Date"], errors="coerce"
    )
    for column in ["Quantity", "Unit_Price", "Unit_Cost"]:
        numeric_values = pd.to_numeric(cleaned_data[column], errors="coerce")
        invalid_values = cleaned_data[column].notna() & numeric_values.isna()
        if invalid_values.any():
            raise ValueError(
                "{} contains values that are not numeric.".format(column)
            )
        cleaned_data[column] = numeric_values

    required_columns = ["Order_ID", "Order_Date", "Product", "Unit_Price"]
    missing_required = cleaned_data[required_columns].isna().sum()
    if missing_required.any():
        raise ValueError(
            "Cannot safely clean rows with missing required values: {}".format(
                missing_required[missing_required > 0].to_dict()
            )
        )

    missing_quantity_count = int(cleaned_data["Quantity"].isna().sum())
    if missing_quantity_count:
        if cleaned_data["Quantity"].dropna().empty:
            raise ValueError("Quantity is entirely missing; a median cannot be used.")
        median_quantity = cleaned_data["Quantity"].median()
        cleaned_data["Quantity"] = (
            cleaned_data["Quantity"].fillna(median_quantity).round().astype(int)
        )

    missing_cost_count = int(cleaned_data["Unit_Cost"].isna().sum())
    if missing_cost_count:
        product_cost_medians = cleaned_data.groupby("Product")["Unit_Cost"].transform(
            "median"
        )
        cleaned_data["Unit_Cost"] = cleaned_data["Unit_Cost"].fillna(
            product_cost_medians
        )
        if cleaned_data["Unit_Cost"].isna().any():
            if cleaned_data["Unit_Cost"].dropna().empty:
                raise ValueError("Unit_Cost is entirely missing; a median cannot be used.")
            cleaned_data["Unit_Cost"] = cleaned_data["Unit_Cost"].fillna(
                cleaned_data["Unit_Cost"].median()
            )

    missing_city_count = int(cleaned_data["City"].isna().sum())
    cleaned_data["City"] = cleaned_data["City"].fillna("Unknown")

    for column in ["Category", "Region", "Customer_ID", "Payment_Method"]:
        cleaned_data[column] = cleaned_data[column].fillna("Unknown")

    quality_issues = inspect_data_quality(cleaned_data)
    invalid_issue_names = [
        "missing_values",
        "invalid_dates",
        "invalid_quantity_values",
        "invalid_price_values",
        "invalid_cost_values",
        "non_positive_quantities",
        "non_positive_prices",
        "negative_costs",
        "city_region_conflicts",
        "product_category_conflicts",
    ]
    remaining_issues = {
        issue: quality_issues[issue]
        for issue in invalid_issue_names
        if quality_issues[issue] > 0
    }
    if remaining_issues:
        raise ValueError(
            "Cleaned data still has issues that need review: {}".format(
                remaining_issues
            )
        )

    cleaning_summary = {
        "duplicate_rows_removed": duplicate_count,
        "missing_quantities_filled": missing_quantity_count,
        "missing_unit_costs_filled": missing_cost_count,
        "missing_cities_labeled_unknown": missing_city_count,
    }
    return cleaned_data, cleaning_summary


def save_cleaned_data(
    cleaned_data: pd.DataFrame, output_file: str | Path = CLEANED_DATA_FILE
) -> None:
    """Save the cleaned DataFrame to a new CSV file."""
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_data.to_csv(output_path, index=False, date_format="%Y-%m-%d")
    print("Cleaned data saved to: {}".format(output_path))


def main() -> None:
    """Inspect, clean, and save the sales data."""
    raw_data = load_sales_data()
    print("Raw data quality checks:")
    raw_issues = inspect_data_quality(raw_data)
    print("Quality summary: {}".format(raw_issues))

    cleaned_data, cleaning_summary = clean_sales_data(raw_data)
    print("Cleaning actions: {}".format(cleaning_summary))
    print("Raw rows: {}".format(len(raw_data)))
    print("Cleaned rows: {}".format(len(cleaned_data)))
    save_cleaned_data(cleaned_data)


if __name__ == "__main__":
    main()

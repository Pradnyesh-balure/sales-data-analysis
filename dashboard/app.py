"""Interactive Streamlit dashboard for the sales analysis project."""

from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "dataset" / "sales_enriched.csv"
REQUIRED_COLUMNS = {
    "Order_Date",
    "Product",
    "Category",
    "City",
    "Region",
    "Quantity",
    "Payment_Method",
    "Revenue",
    "Total_Cost",
    "Profit",
    "Profit_Margin",
}


st.set_page_config(
    page_title="Sales Analysis Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_sales_data(file_path: Path) -> pd.DataFrame:
    """Load enriched sales data and parse its order dates."""
    data = pd.read_csv(file_path)
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        raise ValueError(
            "The enriched CSV is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    data["Order_Date"] = pd.to_datetime(data["Order_Date"], errors="coerce")
    data = data.dropna(subset=["Order_Date"]).copy()
    return data


def money(value: float) -> str:
    """Format a number as Indian rupees."""
    return "₹{:,.0f}".format(value)


st.title("Sales Analysis Dashboard")
st.caption("Explore revenue, profit, products, locations, and payment methods.")

if not DATA_FILE.is_file():
    st.error("Enriched sales data was not found.")
    st.code("python -m src.data_cleaning\npython -m src.sales_analysis")
    st.caption("Run these commands from the project root, then reload this page.")
    st.stop()

try:
    sales = load_sales_data(DATA_FILE)
except (OSError, ValueError, pd.errors.ParserError) as error:
    st.error("Could not load the enriched sales data: {}".format(error))
    st.stop()

if sales.empty:
    st.warning("The enriched sales file has no rows with valid order dates.")
    st.stop()

with st.sidebar:
    st.header("Filters")

    min_date = sales["Order_Date"].min().date()
    max_date = sales["Order_Date"].max().date()
    selected_dates = st.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    category_options = sorted(sales["Category"].dropna().unique().tolist())
    selected_categories = st.multiselect(
        "Category", category_options, default=category_options
    )
    region_options = sorted(sales["Region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Region", region_options, default=region_options)
    city_options = sorted(sales["City"].dropna().unique().tolist())
    selected_cities = st.multiselect("City", city_options, default=city_options)
    payment_options = sorted(sales["Payment_Method"].dropna().unique().tolist())
    selected_payments = st.multiselect(
        "Payment method", payment_options, default=payment_options
    )

filtered = sales.copy()
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[
        filtered["Order_Date"].dt.date.between(start_date, end_date)
    ]

filtered = filtered[
    filtered["Category"].isin(selected_categories)
    & filtered["Region"].isin(selected_regions)
    & filtered["City"].isin(selected_cities)
    & filtered["Payment_Method"].isin(selected_payments)
]

if filtered.empty:
    st.info("No sales match these filters. Change or clear one or more filters.")
    st.stop()

total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
total_orders = len(filtered)
units_sold = filtered["Quantity"].sum()
average_margin = (
    total_profit / total_revenue * 100 if total_revenue else 0
)

metric_columns = st.columns(4)
metric_columns[0].metric("Revenue", money(total_revenue))
metric_columns[1].metric("Profit", money(total_profit))
metric_columns[2].metric("Orders", "{:,}".format(total_orders))
metric_columns[3].metric("Units sold", "{:,.0f}".format(units_sold))
st.caption("Average profit margin: {:.1f}%".format(average_margin))

monthly = (
    filtered.assign(Month=filtered["Order_Date"].dt.to_period("M").astype(str))
    .groupby("Month")[["Revenue", "Profit"]]
    .sum()
    .sort_index()
)

left_column, right_column = st.columns(2)
with left_column:
    st.subheader("Revenue and profit over time")
    st.line_chart(monthly)

with right_column:
    st.subheader("Revenue by category")
    category_sales = (
        filtered.groupby("Category")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    st.bar_chart(category_sales)

left_column, right_column = st.columns(2)
with left_column:
    st.subheader("Top cities by revenue")
    city_sales = (
        filtered.groupby("City")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    st.bar_chart(city_sales)

with right_column:
    st.subheader("Payment methods")
    payment_sales = (
        filtered.groupby("Payment_Method")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    st.bar_chart(payment_sales)

st.subheader("Sales records")
display_columns = [
    "Order_Date",
    "Order_ID",
    "Product",
    "Category",
    "City",
    "Region",
    "Quantity",
    "Revenue",
    "Profit",
    "Profit_Margin",
    "Payment_Method",
]
st.dataframe(
    filtered[display_columns].sort_values("Order_Date", ascending=False),
    use_container_width=True,
    hide_index=True,
)

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_data,
    file_name="sales_filtered.csv",
    mime="text/csv",
)

# Sales Data Analysis Dashboard

Python, Pandas aur Streamlit se banaya gaya sales analysis project.
Isme sales, profit, filters aur charts ka interactive dashboard hai.

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m src.generate_dataset
python -m src.data_cleaning
python -m src.sales_analysis
python -m streamlit run dashboard/app.py
```

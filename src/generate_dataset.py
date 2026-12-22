"""Create a reproducible sample sales dataset for the project."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_ROOT / "dataset" / "sales.csv"
RANDOM_SEED = 42

FIELDNAMES = [
    "Order_ID",
    "Order_Date",
    "Product",
    "Category",
    "City",
    "Region",
    "Quantity",
    "Unit_Price",
    "Unit_Cost",
    "Customer_ID",
    "Payment_Method",
]

PRODUCTS = {
    "Wireless Mouse": ("Electronics", 500, 1500),
    "Bluetooth Speaker": ("Electronics", 1200, 4500),
    "USB-C Charger": ("Electronics", 400, 1800),
    "Office Chair": ("Furniture", 4500, 12000),
    "Study Desk": ("Furniture", 6000, 18000),
    "Water Bottle": ("Home & Kitchen", 250, 900),
    "Cookware Set": ("Home & Kitchen", 1800, 6000),
    "Cotton T-Shirt": ("Clothing", 400, 1200),
    "Running Shoes": ("Clothing", 1800, 6500),
    "Notebook Pack": ("Stationery", 150, 600),
    "Backpack": ("Accessories", 900, 3500),
    "Desk Lamp": ("Home & Kitchen", 700, 2500),
}

CITY_REGIONS = {
    "Delhi": "North",
    "Jaipur": "North",
    "Lucknow": "North",
    "Mumbai": "West",
    "Pune": "West",
    "Ahmedabad": "West",
    "Bengaluru": "South",
    "Chennai": "South",
    "Hyderabad": "South",
    "Kolkata": "East",
    "Bhubaneswar": "East",
    "Bhopal": "Central",
}

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Cash", "Net Banking"]


def create_sales_rows(rng):
    """Build 600 generated records, then add a few learning-quality issues."""
    start_date = date(2023, 1, 1)
    last_date = date(2025, 12, 31)
    date_range_days = (last_date - start_date).days
    rows = []

    for order_number in range(1, 601):
        product = rng.choice(list(PRODUCTS))
        category, lowest_price, highest_price = PRODUCTS[product]
        city = rng.choice(list(CITY_REGIONS))
        unit_price = rng.randint(lowest_price, highest_price)
        cost_fraction = rng.uniform(0.55, 0.78)
        order_date = start_date + timedelta(days=rng.randint(0, date_range_days))

        rows.append(
            {
                "Order_ID": "ORD-{:06d}".format(order_number),
                "Order_Date": order_date.isoformat(),
                "Product": product,
                "Category": category,
                "City": city,
                "Region": CITY_REGIONS[city],
                "Quantity": rng.randint(1, 10),
                "Unit_Price": unit_price,
                "Unit_Cost": round(unit_price * cost_fraction, 2),
                "Customer_ID": "CUS-{:04d}".format(rng.randint(1, 350)),
                "Payment_Method": rng.choice(PAYMENT_METHODS),
            }
        )

    # Blank cells are intentional examples for the later data-cleaning phase.
    for column, number_of_blanks in [
        ("Quantity", 3),
        ("City", 3),
        ("Unit_Cost", 2),
    ]:
        for row_index in rng.sample(range(len(rows)), number_of_blanks):
            rows[row_index][column] = ""

    # Copy complete records so duplicate detection can be practiced later.
    complete_rows = [
        row for row in rows if all(row[field] != "" for field in FIELDNAMES)
    ]
    rows.extend(dict(row) for row in rng.sample(complete_rows, 5))
    return rows


def main():
    rng = random.Random(RANDOM_SEED)
    rows = create_sales_rows(rng)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print("Created: {}".format(OUTPUT_FILE))
    print("Rows (not including the header): {}".format(len(rows)))
    print("Intentional duplicate rows added: 5")
    print("Intentional blank values: Quantity=3, City=3, Unit_Cost=2")


if __name__ == "__main__":
    main()


from pathlib import Path

import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[2]
    input_path = project_root / "data" / "raw" / "Online Retail.xlsx"
    output_dir = project_root / "data" / "processed"
    output_path = output_dir / "retail_sales_cleaned.csv"

    output_dir.mkdir(parents=True, exist_ok=True)

    print("Loading raw retail data...")
    df = pd.read_excel(input_path)

    original_rows = len(df)

    # Remove exact duplicate rows only.
    df = df.drop_duplicates()

    # Standardize column names for easier use in Python and SQL.
    df.columns = [
        column.strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    # Normalize text fields without removing records.
    df["description"] = df["description"].str.strip()
    df["country"] = df["country"].str.strip()

    # Add explicit flags so unusual transactions remain traceable.
    df["is_return_or_negative_quantity"] = df["quantity"] < 0
    df["has_invalid_price"] = df["unitprice"] <= 0
    df["has_missing_customer_id"] = df["customerid"].isna()
    df["has_missing_description"] = df["description"].isna()

    # Revenue before returns/adjustments; not a final net-sales metric.
    df["line_amount"] = df["quantity"] * df["unitprice"]

    # Save all deduplicated records; do not silently discard unusual rows.
    df.to_csv(output_path, index=False)

    print("\nCleaning summary")
    print("----------------")
    print(f"Rows before deduplication: {original_rows:,}")
    print(f"Rows after deduplication:  {len(df):,}")
    print(f"Duplicate rows removed:   {original_rows - len(df):,}")
    print(f"Negative quantity rows:   {df['is_return_or_negative_quantity'].sum():,}")
    print(f"Non-positive price rows:  {df['has_invalid_price'].sum():,}")
    print(f"Missing customer IDs:     {df['has_missing_customer_id'].sum():,}")
    print(f"Missing descriptions:     {df['has_missing_description'].sum():,}")
    print(f"\nSaved cleaned data to: {output_path}")


if __name__ == "__main__":
    main()


from pathlib import Path

import pandas as pd
import psycopg


def main():
    # Find the project root.
    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "data" / "analytics"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "customer_rfm_segments.csv"

    # Connect to the local PostgreSQL database.
    db_config = {
        "dbname": "retail_intelligence",
        "user": "saimanohar",
        "host": "localhost",
        "port": 5432,
    }

    query = """
        SELECT
            customer_id,
            last_purchase_date,
            recency_days,
            frequency,
            monetary_value,
            recency_score,
            frequency_score,
            monetary_score,
            customer_segment
        FROM customer_rfm_segments
        ORDER BY monetary_value DESC;
    """

    print("Connecting to PostgreSQL...")

    with psycopg.connect(**db_config) as conn:
        df = pd.read_sql_query(query, conn)

    if df.empty:
        raise RuntimeError("The RFM view returned no customers.")

    # Save the customer-level results.
    df.to_csv(output_path, index=False)

    # Summarize each customer segment.
    summary = (
        df.groupby("customer_segment")
        .agg(
            customer_count=("customer_id", "count"),
            total_gross_sales=("monetary_value", "sum"),
            average_customer_spend=("monetary_value", "mean"),
            average_invoice_frequency=("frequency", "mean"),
            average_recency_days=("recency_days", "mean"),
        )
        .round(2)
        .sort_values("total_gross_sales", ascending=False)
    )

    print("\nCustomer RFM Summary")
    print("====================")
    print(summary.to_string())

    print(f"\nTotal customers analyzed: {len(df):,}")
    print(f"Unique customers: {df['customer_id'].nunique():,}")
    print(f"\nSaved customer-level results to:\n{output_path}")


if __name__ == "__main__":
    main()

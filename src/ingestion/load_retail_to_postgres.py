
from pathlib import Path

import pandas as pd
import psycopg


def main():
    # Locate the project directory and cleaned CSV file.
    project_root = Path(__file__).resolve().parents[2]
    csv_path = project_root / "data" / "processed" / "retail_sales_cleaned.csv"

    # Local PostgreSQL connection settings.
    db_config = {
        "dbname": "retail_intelligence",
        "user": "saimanohar",
        "host": "localhost",
        "port": 5432,
    }

    columns = [
        "invoiceno",
        "stockcode",
        "description",
        "quantity",
        "invoicedate",
        "unitprice",
        "customerid",
        "country",
        "is_return_or_negative_quantity",
        "has_invalid_price",
        "has_missing_customer_id",
        "has_missing_description",
        "line_amount",
    ]

    copy_sql = """
        COPY retail_transactions (
            invoice_no,
            stock_code,
            description,
            quantity,
            invoice_date,
            unit_price,
            customer_id,
            country,
            is_return_or_negative_quantity,
            has_invalid_price,
            has_missing_customer_id,
            has_missing_description,
            line_amount
        ) FROM STDIN
    """

    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned CSV not found: {csv_path}")

    print("Connecting to PostgreSQL...")

    total_loaded = 0

    with psycopg.connect(**db_config) as conn:
        with conn.cursor() as cur:
            # Prevent accidental duplicate loading.
            cur.execute("SELECT COUNT(*) FROM retail_transactions")
            existing_rows = cur.fetchone()[0]

            if existing_rows > 0:
                raise RuntimeError(
                    f"The table already contains {existing_rows:,} rows. "
                    "No data was loaded. Clear the table deliberately "
                    "before attempting a reload."
                )

            print("Starting bulk data load...")

            with cur.copy(copy_sql) as copy:
                for chunk in pd.read_csv(
                    csv_path,
                    chunksize=10_000,
                    parse_dates=["invoicedate"],
                ):
                    for row in chunk[columns].itertuples(
                        index=False, name=None
                    ):
                        # Convert Pandas missing values and special types
                        # into values PostgreSQL can accept.
                        clean_row = []
                        for value in row:
                            if pd.isna(value):
                                value = None
                            elif isinstance(value, pd.Timestamp):
                                value = value.to_pydatetime()
                            elif hasattr(value, "item"):
                                value = value.item()

                            clean_row.append(value)

                        copy.write_row(clean_row)

                    total_loaded += len(chunk)
                    print(f"Rows processed: {total_loaded:,}")

            cur.execute("SELECT COUNT(*) FROM retail_transactions")
            database_rows = cur.fetchone()[0]

            if database_rows != total_loaded:
                raise RuntimeError(
                    f"Row count mismatch: processed {total_loaded:,}, "
                    f"database contains {database_rows:,}."
                )

    print("\nData load completed successfully!")
    print(f"Rows loaded: {total_loaded:,}")
    print(f"Database: {db_config['dbname']}")
    print("Table: retail_transactions")


if __name__ == "__main__":
    main()


from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "retail_sales_cleaned.csv"


def test_processed_dataset_exists():
    assert DATA_PATH.exists(), "Processed dataset was not created"


def test_processed_dataset_has_expected_columns():
    df = pd.read_csv(DATA_PATH)

    expected_columns = {
        "invoiceno",
        "stockcode",
        "quantity",
        "invoicedate",
        "unitprice",
        "line_amount",
        "is_return_or_negative_quantity",
        "has_invalid_price",
        "has_missing_customer_id",
        "has_missing_description",
    }

    assert expected_columns.issubset(set(df.columns))


def test_processed_dataset_has_no_exact_duplicate_rows():
    df = pd.read_csv(DATA_PATH)

    assert not df.duplicated().any()


def test_quality_flags_match_the_data():
    df = pd.read_csv(DATA_PATH)

    assert (
        df["is_return_or_negative_quantity"]
        == (df["quantity"] < 0)
    ).all()

    assert (
        df["has_invalid_price"]
        == (df["unitprice"] <= 0)
    ).all()

    assert (
        df["has_missing_customer_id"]
        == df["customerid"].isna()
    ).all()

    assert (
        df["has_missing_description"]
        == df["description"].isna()
    ).all()


def test_line_amount_is_quantity_times_unit_price():
    df = pd.read_csv(DATA_PATH)

    expected_amount = df["quantity"] * df["unitprice"]

    assert (
        (df["line_amount"] - expected_amount).abs() < 0.000001
    ).all()

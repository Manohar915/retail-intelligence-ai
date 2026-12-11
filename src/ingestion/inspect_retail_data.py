
from pathlib import Path

import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[2]
    data_path = project_root / "data" / "raw" / "Online Retail.xlsx"

    print("Loading retail dataset...")
    df = pd.read_excel(data_path)

    print(f"\nDataset shape: {df.shape}")
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nQuantity statistics:")
    print(df["Quantity"].describe())

    print("\nUnit price statistics:")
    print(df["UnitPrice"].describe())

    print("\nNegative quantity records:", (df["Quantity"] < 0).sum())
    print("Zero or negative price records:", (df["UnitPrice"] <= 0).sum())

    print("\nInvoice number examples:")
    print(df["InvoiceNo"].head(10).tolist())


if __name__ == "__main__":
    main()

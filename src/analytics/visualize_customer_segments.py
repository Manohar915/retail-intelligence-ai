
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[2]
    input_path = (
        project_root
        / "data"
        / "analytics"
        / "customer_rfm_segments.csv"
    )
    output_dir = project_root / "reports" / "charts"
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(
            f"RFM results not found: {input_path}. "
            "Run customer_segmentation.py first."
        )

    df = pd.read_csv(input_path)

    summary = (
        df.groupby("customer_segment")
        .agg(
            customer_count=("customer_id", "count"),
            total_gross_sales=("monetary_value", "sum"),
            average_customer_spend=("monetary_value", "mean"),
        )
        .sort_values("customer_count", ascending=False)
    )

    # Chart 1: Number of customers by segment.
    ax = summary["customer_count"].plot.bar()
    ax.set_title("Customers by RFM Segment")
    ax.set_xlabel("Customer Segment")
    ax.set_ylabel("Number of Customers")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "customers_by_segment.png", dpi=150)
    plt.close()

    # Chart 2: Gross sales by segment.
    sales_summary = summary.sort_values(
        "total_gross_sales", ascending=False
    )
    ax = sales_summary["total_gross_sales"].plot.bar()
    ax.set_title("Gross Sales by RFM Segment")
    ax.set_xlabel("Customer Segment")
    ax.set_ylabel("Gross Sales")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "sales_by_segment.png", dpi=150)
    plt.close()

    # Chart 3: Average spend by segment.
    spend_summary = summary.sort_values(
        "average_customer_spend", ascending=False
    )
    ax = spend_summary["average_customer_spend"].plot.bar()
    ax.set_title("Average Customer Spend by RFM Segment")
    ax.set_xlabel("Customer Segment")
    ax.set_ylabel("Average Gross Spend per Customer")
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "average_spend_by_segment.png", dpi=150)
    plt.close()

    print("Customer segment visualizations created:")
    for filename in [
        "customers_by_segment.png",
        "sales_by_segment.png",
        "average_spend_by_segment.png",
    ]:
        print(output_dir / filename)


if __name__ == "__main__":
    main()

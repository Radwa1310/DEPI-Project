
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "eda_results"


def load_dashboard_data():

    # Load CSV files
    category_stats = pd.read_csv(
        DATA_DIR / "category_stats.csv"
    )

    customer_summary = pd.read_csv(
        DATA_DIR / "customer_summary.csv"
    )

    monthly_sales = pd.read_csv(
        DATA_DIR / "monthly_sales.csv"
    )

    state_revenue = pd.read_csv(
        DATA_DIR / "state_revenue.csv"
    )

    key_findings_df = pd.read_csv(
        DATA_DIR / "key_findings.csv"
    )

    # Convert dates
    monthly_sales["month"] = pd.to_datetime(
        monthly_sales["month"]
    )

    customer_summary["first_order"] = pd.to_datetime(
        customer_summary["first_order"]
    )

    customer_summary["last_order"] = pd.to_datetime(
        customer_summary["last_order"]
    )

    # Convert key findings into dictionary
    key_column = key_findings_df.columns[0]
    value_column = key_findings_df.columns[1]

    key_findings = dict(
        zip(
            key_findings_df[key_column],
            key_findings_df[value_column]
        )
    )

    return {
        "category_stats": category_stats,
        "customer_summary": customer_summary,
        "monthly_sales": monthly_sales,
        "state_revenue": state_revenue,
        "key_findings": key_findings
    }



def calculate_rfm(customer_summary):

    rfm = customer_summary.copy()

    # Reference date
    snapshot = rfm["last_order"].max() + pd.Timedelta(days=1)

    # RFM Metrics
    rfm["recency"] = (
        snapshot - rfm["last_order"]
    ).dt.days

    rfm["frequency"] = rfm["n_orders"]

    rfm["monetary"] = rfm["total_spend"]

    # RFM Scores
    rfm["r_score"] = pd.qcut(
        rfm["recency"],
        5,
        labels=[5, 4, 3, 2, 1]
    ).astype(int)

    rfm["m_score"] = pd.qcut(
        rfm["monetary"],
        5,
        labels=[1, 2, 3, 4, 5]
    ).astype(int)

    # Customer Segmentation
    def rfm_segment(r, m, n):

        if n >= 2:
            return "Loyal & Repeat"

        if r >= 4:
            return "New / Promising"

        if r == 3:
            return "Potential"

        if m >= 3:
            return "Hibernating"

        return "Lost / One-time"

    rfm["segment"] = [
        rfm_segment(r, m, n)
        for r, m, n in zip(
            rfm["r_score"],
            rfm["m_score"],
            rfm["frequency"]
        )
    ]

    return rfm

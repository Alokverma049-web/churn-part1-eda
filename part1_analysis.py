"""
Part 1: Data Audit, EDA & Business Understanding
D2C Customer Churn Capstone — generates charts and report inputs.
Run: python part1_analysis.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
SNAPSHOT = pd.Timestamp("2025-09-30")

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 120


def load_data() -> dict[str, pd.DataFrame]:
    customers = pd.read_csv(DATA / "customers.csv", parse_dates=["signup_date"])
    orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
    tickets = pd.read_csv(DATA / "support_tickets.csv", parse_dates=["ticket_date"])
    web = pd.read_csv(DATA / "web_events_snapshot.csv", parse_dates=["snapshot_date"])
    labels = pd.read_csv(DATA / "churn_labels.csv", parse_dates=["snapshot_date"])
    interventions = pd.read_csv(
        DATA / "intervention_history.csv", parse_dates=["snapshot_date"]
    )
    return {
        "customers": customers,
        "orders": orders,
        "tickets": tickets,
        "web": web,
        "labels": labels,
        "interventions": interventions,
    }


def quality_tables(dfs: dict[str, pd.DataFrame]) -> dict:
    reports = {}
    for name, df in dfs.items():
        reports[name] = pd.DataFrame(
            {
                "missing_count": df.isnull().sum(),
                "missing_pct": (df.isnull().sum() / len(df) * 100).round(2),
                "unique_values": df.nunique(),
                "dtype": df.dtypes.astype(str),
            }
        )
    return reports


def main() -> dict:
    CHARTS.mkdir(exist_ok=True)
    dfs = load_data()
    customers = dfs["customers"]
    orders = dfs["orders"]
    tickets = dfs["tickets"]
    web = dfs["web"]
    labels = dfs["labels"]
    interventions = dfs["interventions"]

    orders_pre = orders[orders["order_date"] <= SNAPSHOT].copy()
    orders_post = orders[orders["order_date"] > SNAPSHOT]

    dup_customers = int(customers["customer_id"].duplicated().sum())
    dup_orders = int(orders["order_id"].duplicated().sum())
    dup_suffix = int(orders["order_id"].astype(str).str.endswith("_DUP").sum())
    orphan_orders = int(
        (~orders["customer_id"].isin(customers["customer_id"])).sum()
    )
    orders_before_signup = orders_pre.merge(
        customers[["customer_id", "signup_date"]], on="customer_id"
    )
    invalid_order_dates = int(
        (orders_before_signup["order_date"] < orders_before_signup["signup_date"]).sum()
    )
    post_snapshot_tickets = int((tickets["ticket_date"] > SNAPSHOT).sum())

    churn_rate = float(labels["churn_next_60d"].mean())
    churn_counts = labels["churn_next_60d"].value_counts().sort_index()

    # Chart 1: churn distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    churn_counts.plot.bar(
        ax=ax,
        color=["#4C78A8", "#E45756"],
        edgecolor="white",
    )
    ax.set_title(
        f"60-Day Churn Distribution (n={len(labels):,}, rate={churn_rate:.1%})"
    )
    ax.set_xlabel("churn_next_60d (0=retained, 1=churned)")
    ax.set_ylabel("Customers")
    ax.set_xticklabels(["Retained", "Churned"], rotation=0)
    for i, v in enumerate(churn_counts.values):
        ax.text(i, v + 20, f"{v:,}", ha="center", fontsize=10)
    plt.tight_layout()
    fig.savefig(CHARTS / "01_churn_distribution.png")
    plt.close(fig)

    # Chart 2: order frequency (pre-snapshot)
    order_counts = orders_pre.groupby("customer_id")["order_id"].count()
    fig, ax = plt.subplots(figsize=(8, 4))
    order_counts.clip(upper=20).hist(bins=20, ax=ax, color="#4C78A8", edgecolor="white")
    ax.set_title(
        f"Pre-Snapshot Order Frequency per Customer (median={order_counts.median():.0f})"
    )
    ax.set_xlabel("Number of orders (clipped at 20)")
    ax.set_ylabel("Customers")
    plt.tight_layout()
    fig.savefig(CHARTS / "02_order_frequency.png")
    plt.close(fig)

    # Chart 3: monetary by churn (pre-snapshot only)
    rev = (
        orders_pre.merge(labels[["customer_id", "churn_next_60d"]], on="customer_id")
        .groupby(["customer_id", "churn_next_60d"])["gross_amount"]
        .sum()
        .reset_index(name="total_gross_inr")
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.boxplot(
        data=rev,
        x="churn_next_60d",
        y="total_gross_inr",
        hue="churn_next_60d",
        palette=["#4C78A8", "#E45756"],
        legend=False,
        ax=ax,
    )
    ax.set_title("Pre-Snapshot Total Spend by 60-Day Churn Outcome")
    ax.set_xlabel("churn_next_60d")
    ax.set_ylabel("Total gross_amount (INR)")
    ax.set_xticklabels(["Retained", "Churned"])
    plt.tight_layout()
    fig.savefig(CHARTS / "03_revenue_by_churn.png")
    plt.close(fig)

    # Chart 4: support tickets by churn
    ticket_n = (
        tickets.merge(labels[["customer_id", "churn_next_60d"]], on="customer_id")
        .groupby("customer_id")
        .agg(ticket_count=("ticket_id", "count"), churn_next_60d=("churn_next_60d", "first"))
    )
    customers_no_tickets = customers[
        ~customers["customer_id"].isin(tickets["customer_id"])
    ].copy()
    no_tix = customers_no_tickets.merge(
        labels[["customer_id", "churn_next_60d"]], on="customer_id"
    )
    no_tix["ticket_count"] = 0
    ticket_all = pd.concat(
        [
            ticket_n.reset_index()[["customer_id", "ticket_count", "churn_next_60d"]],
            no_tix[["customer_id", "ticket_count", "churn_next_60d"]],
        ],
        ignore_index=True,
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(
        data=ticket_all.groupby("churn_next_60d")["ticket_count"].mean().reset_index(),
        x="churn_next_60d",
        y="ticket_count",
        hue="churn_next_60d",
        palette=["#4C78A8", "#E45756"],
        legend=False,
        ax=ax,
    )
    ax.set_title("Average Support Tickets per Customer by Churn Outcome")
    ax.set_xlabel("churn_next_60d")
    ax.set_ylabel("Mean ticket count")
    ax.set_xticklabels(["Retained", "Churned"])
    plt.tight_layout()
    fig.savefig(CHARTS / "04_support_tickets_by_churn.png")
    plt.close(fig)

    # Chart 5: monthly order volume (pre-snapshot)
    orders_pre["year_month"] = orders_pre["order_date"].dt.to_period("M")
    monthly = orders_pre.groupby("year_month")["order_id"].count()
    fig, ax = plt.subplots(figsize=(12, 4))
    monthly.plot(ax=ax, marker="o", color="#4C78A8")
    ax.axvline(pd.Period("2025-09", freq="M"), color="#E45756", ls="--", label="Snapshot")
    ax.set_title("Monthly Order Volume (pre-snapshot orders only)")
    ax.set_ylabel("Orders")
    ax.legend()
    plt.tight_layout()
    fig.savefig(CHARTS / "05_monthly_orders.png")
    plt.close(fig)

    # Chart 6: return rate by churn
    ret = (
        orders_pre.merge(labels[["customer_id", "churn_next_60d"]], on="customer_id")
        .groupby("customer_id")
        .agg(
            return_rate=("returned", "mean"),
            churn_next_60d=("churn_next_60d", "first"),
        )
    )
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.boxplot(
        data=ret,
        x="churn_next_60d",
        y="return_rate",
        hue="churn_next_60d",
        palette=["#4C78A8", "#E45756"],
        legend=False,
        ax=ax,
    )
    ax.set_title("Customer Return Rate (pre-snapshot) by Churn Outcome")
    ax.set_xlabel("churn_next_60d")
    ax.set_ylabel("Share of orders returned")
    ax.set_xticklabels(["Retained", "Churned"])
    plt.tight_layout()
    fig.savefig(CHARTS / "06_return_rate_by_churn.png")
    plt.close(fig)

    # Hypothesis metrics
    snapshot = SNAPSHOT
    last_order = (
        orders_pre.groupby("customer_id")["order_date"]
        .max()
        .reset_index(name="last_order_date")
    )
    last_order["recency_days"] = (snapshot - last_order["last_order_date"]).dt.days
    h2 = last_order.merge(labels, on="customer_id")
    recency_churned = float(h2[h2["churn_next_60d"] == 1]["recency_days"].mean())
    recency_retained = float(h2[h2["churn_next_60d"] == 0]["recency_days"].mean())

    fig, ax = plt.subplots(figsize=(7, 4))
    sns.boxplot(
        data=h2, x="churn_next_60d", y="recency_days", hue="churn_next_60d",
        palette=["#4C78A8", "#E45756"], legend=False, ax=ax,
    )
    ax.set_title("Days Since Last Pre-Snapshot Order vs Churn")
    ax.set_xticklabels(["Retained", "Churned"])
    plt.tight_layout()
    fig.savefig(CHARTS / "07_recency_vs_churn.png")
    plt.close(fig)

    h1_churned = float(ticket_all[ticket_all["churn_next_60d"] == 1]["ticket_count"].mean())
    h1_retained = float(ticket_all[ticket_all["churn_next_60d"] == 0]["ticket_count"].mean())
    h1_3plus = ticket_all.assign(high_tickets=ticket_all["ticket_count"] >= 3)
    churn_3plus = float(h1_3plus[h1_3plus["high_tickets"]]["churn_next_60d"].mean())
    churn_under3 = float(h1_3plus[~h1_3plus["high_tickets"]]["churn_next_60d"].mean())

    cat_div = (
        orders_pre.groupby("customer_id")["category"]
        .nunique()
        .reset_index(name="category_count")
    )
    h3 = cat_div.merge(labels, on="customer_id")
    single_cat_churn = float(
        h3[h3["category_count"] == 1]["churn_next_60d"].mean()
    )
    multi_cat_churn = float(
        h3[h3["category_count"] >= 2]["churn_next_60d"].mean()
    )

    disc = (
        orders_pre.groupby("customer_id")["discount_pct"]
        .mean()
        .reset_index(name="avg_discount")
    )
    h4 = disc.merge(labels, on="customer_id")
    high_disc = h4["avg_discount"] >= h4["avg_discount"].median()
    churn_high_disc = float(h4[high_disc]["churn_next_60d"].mean())
    churn_low_disc = float(h4[~high_disc]["churn_next_60d"].mean())

    h5 = web.merge(labels, on="customer_id")
    inactive = h5["sessions_30d"] == 0
    churn_inactive = float(h5[inactive]["churn_next_60d"].mean())
    churn_active = float(h5[~inactive]["churn_next_60d"].mean())

    issue_top = (
        tickets.merge(labels, on="customer_id")
        .groupby("issue_type")["churn_next_60d"]
        .mean()
        .sort_values(ascending=False)
        .head(3)
    )

    outlier_orders = orders_pre[orders_pre["gross_amount"] > 10000]
    gross_q99 = float(orders_pre["gross_amount"].quantile(0.99))

    metrics = {
        "n_customers": len(customers),
        "n_orders_total": len(orders),
        "n_orders_pre": len(orders_pre),
        "n_orders_post": len(orders_post),
        "n_tickets": len(tickets),
        "churn_rate": churn_rate,
        "churned_n": int(churn_counts.get(1, 0)),
        "retained_n": int(churn_counts.get(0, 0)),
        "dup_customers": dup_customers,
        "dup_orders": dup_orders,
        "dup_suffix_orders": dup_suffix,
        "orphan_orders": orphan_orders,
        "invalid_order_dates": invalid_order_dates,
        "post_snapshot_tickets": post_snapshot_tickets,
        "loyalty_null_pct": round(
            customers["loyalty_tier"].isnull().mean() * 100, 2
        ),
        "skin_null_pct": round(customers["skin_type"].isnull().mean() * 100, 2),
        "rating_null_n": int(orders_pre["rating"].isnull().sum()),
        "h1_churned_tickets": round(h1_churned, 3),
        "h1_retained_tickets": round(h1_retained, 3),
        "churn_3plus_tickets": round(churn_3plus, 3),
        "churn_under3_tickets": round(churn_under3, 3),
        "recency_churned": round(recency_churned, 1),
        "recency_retained": round(recency_retained, 1),
        "single_cat_churn": round(single_cat_churn, 3),
        "multi_cat_churn": round(multi_cat_churn, 3),
        "churn_high_disc": round(churn_high_disc, 3),
        "churn_low_disc": round(churn_low_disc, 3),
        "churn_inactive_web": round(churn_inactive, 3),
        "churn_active_web": round(churn_active, 3),
        "top_issues": issue_top.to_dict(),
        "outlier_orders_n": len(outlier_orders),
        "gross_q99": round(gross_q99, 2),
        "median_order_freq": float(order_counts.median()),
    }

    (ROOT / "part1_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    main()

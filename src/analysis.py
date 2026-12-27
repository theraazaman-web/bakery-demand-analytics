"""Exploratory, temporal, ABC inventory, and market basket analysis."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_cleaning import WEEKDAY_ORDER


def classify_abc_unrounded(cumulative_pct: float) -> str:
    """Classify ABC tier using unrounded cumulative demand percentage."""
    if cumulative_pct <= 80.0:
        return "A"
    if cumulative_pct <= 95.0:
        return "B"
    return "C"


def compute_item_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Compute product demand counts, share %, and rank (1 line = 1 proxy unit)."""
    counts = (
        df.groupby("Item", observed=True)
        .size()
        .reset_index(name="units")
        .sort_values(["units", "Item"], ascending=[False, True])
        .reset_index(drop=True)
    )
    total = float(counts["units"].sum()) if len(counts) else 0.0
    counts["share_pct"] = (counts["units"] / total * 100.0) if total > 0 else 0.0
    counts["rank"] = range(1, len(counts) + 1)
    return counts.rename(columns={"Item": "item"})


def compute_abc_classification(df: pd.DataFrame) -> pd.DataFrame:
    """Perform demand-based ABC prioritization using unrounded cumulative %."""
    item_sales = compute_item_sales(df)
    if item_sales.empty:
        return pd.DataFrame(
            columns=["item", "units", "share_pct", "cumulative_pct", "abc_class"]
        )

    total_units = float(item_sales["units"].sum())
    item_sales["cumulative_units"] = item_sales["units"].cumsum()
    # Unrounded cumulative percentage used for threshold assignment
    item_sales["cumulative_pct_unrounded"] = item_sales["cumulative_units"] / total_units * 100.0
    item_sales["abc_class"] = item_sales["cumulative_pct_unrounded"].map(classify_abc_unrounded)
    item_sales["cumulative_pct"] = item_sales["cumulative_pct_unrounded"].round(4)
    return item_sales[
        ["rank", "item", "units", "share_pct", "cumulative_units", "cumulative_pct", "cumulative_pct_unrounded", "abc_class"]
    ]


def compute_hourly_demand(df: pd.DataFrame) -> pd.DataFrame:
    """Compute demand totals and shares by hour of day."""
    hourly = (
        df.groupby("hour", observed=True)
        .agg(units=("Item", "size"), transactions=("Transaction", "nunique"))
        .reset_index()
        .sort_values("hour")
    )
    total = float(hourly["units"].sum()) if len(hourly) else 0.0
    hourly["share_pct"] = (hourly["units"] / total * 100.0) if total > 0 else 0.0
    return hourly


def compute_weekday_demand(df: pd.DataFrame) -> pd.DataFrame:
    """Compute weekday totals, recorded date counts, and average demand per recorded date."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "weekday",
                "units",
                "transactions",
                "recorded_dates",
                "avg_units_per_date",
                "share_pct",
            ]
        )

    wd = (
        df.groupby("weekday", observed=False)
        .agg(
            units=("Item", "size"),
            transactions=("Transaction", "nunique"),
            recorded_dates=("date", "nunique"),
        )
        .reset_index()
    )
    wd["weekday"] = pd.Categorical(wd["weekday"], categories=WEEKDAY_ORDER, ordered=True)
    wd = wd.sort_values("weekday").reset_index(drop=True)
    wd["avg_units_per_date"] = wd.apply(
        lambda r: (r["units"] / r["recorded_dates"]) if r["recorded_dates"] > 0 else 0.0,
        axis=1,
    )
    total = float(wd["units"].sum())
    wd["share_pct"] = (wd["units"] / total * 100.0) if total > 0 else 0.0
    return wd


def compute_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Compute monthly demand, recorded days, and flag partial months."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "month",
                "units",
                "transactions",
                "recorded_days",
                "days_in_calendar_month",
                "avg_units_per_recorded_day",
                "is_partial_month",
            ]
        )

    monthly = (
        df.groupby("month", observed=True)
        .agg(
            units=("Item", "size"),
            transactions=("Transaction", "nunique"),
            recorded_days=("date", "nunique"),
        )
        .reset_index()
        .sort_values("month")
        .reset_index(drop=True)
    )
    monthly["days_in_calendar_month"] = pd.to_datetime(monthly["month"] + "-01").dt.days_in_month
    monthly["avg_units_per_recorded_day"] = monthly["units"] / monthly["recorded_days"]
    monthly["is_partial_month"] = monthly["recorded_days"] < monthly["days_in_calendar_month"]
    return monthly


def compute_missing_dates(df: pd.DataFrame) -> dict[str, Any]:
    """Identify calendar span and any missing dates between first and last transaction."""
    if df.empty:
        return {"calendar_days": 0, "recorded_days": 0, "missing_days": 0, "missing_dates": []}

    recorded = pd.to_datetime(df["date"].unique())
    full_range = pd.date_range(recorded.min(), recorded.max(), freq="D")
    missing = sorted(d.strftime("%Y-%m-%d") for d in set(full_range) - set(recorded))
    return {
        "calendar_days": int(len(full_range)),
        "recorded_days": int(len(recorded)),
        "missing_days": int(len(missing)),
        "missing_dates": missing,
    }


def compute_hour_weekday_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Return Weekday (rows) x Hour (columns) demand matrix."""
    pivot = (
        df.pivot_table(
            index="weekday",
            columns="hour",
            values="Item",
            aggfunc="size",
            fill_value=0,
            observed=False,
        )
        .reindex(WEEKDAY_ORDER)
    )
    return pivot


def compute_basket_size_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Compute distribution of items per transaction."""
    baskets = df.groupby("Transaction").size().reset_index(name="basket_size")
    dist = (
        baskets.groupby("basket_size")
        .size()
        .reset_index(name="transaction_count")
        .sort_values("basket_size")
        .reset_index(drop=True)
    )
    total_tx = float(dist["transaction_count"].sum()) if len(dist) else 0.0
    dist["share_pct"] = (dist["transaction_count"] / total_tx * 100.0) if total_tx > 0 else 0.0
    return dist


def compute_market_basket_pairs(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """Compute co-occurring product pairs across distinct Transaction IDs."""
    tx_items = df.groupby("Transaction")["Item"].apply(lambda s: sorted(set(s.astype(str))))
    total_tx = len(tx_items)
    if total_tx == 0:
        return pd.DataFrame(columns=["item_a", "item_b", "pair", "transactions", "support_pct"])

    pair_counts: Counter[tuple[str, str]] = Counter()
    for items in tx_items:
        if len(items) < 2:
            continue
        for a, b in combinations(items, 2):
            pair_counts[(a, b)] += 1

    rows = [
        {
            "item_a": a,
            "item_b": b,
            "pair": f"{a} + {b}",
            "transactions": cnt,
            "support_pct": cnt / total_tx * 100.0,
        }
        for (a, b), cnt in pair_counts.most_common(top_n)
    ]
    return pd.DataFrame(rows)


def compute_full_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute full KPI & breakdown bundle with reconciliation invariants."""
    total_items = int(len(df))
    unique_transactions = int(df["Transaction"].nunique()) if total_items else 0
    unique_products = int(df["Item"].nunique()) if total_items else 0
    avg_basket = (total_items / unique_transactions) if unique_transactions > 0 else 0.0

    item_sales = compute_item_sales(df)
    abc = compute_abc_classification(df)
    hourly = compute_hourly_demand(df)
    weekday = compute_weekday_demand(df)
    monthly = compute_monthly_trends(df)
    missing_dates = compute_missing_dates(df)
    heatmap = compute_hour_weekday_heatmap(df)
    baskets = compute_basket_size_distribution(df)
    pairs = compute_market_basket_pairs(df)

    weekend_summary = (
        df.groupby("day_type", observed=True)
        .agg(
            units=("Item", "size"),
            transactions=("Transaction", "nunique"),
            recorded_dates=("date", "nunique"),
        )
        .reset_index()
    )
    if not weekend_summary.empty:
        weekend_summary["avg_units_per_date"] = (
            weekend_summary["units"] / weekend_summary["recorded_dates"]
        )

    peak_hours = hourly[hourly["hour"].isin([10, 11, 12, 13, 14])]
    peak_units = int(peak_hours["units"].sum()) if not peak_hours.empty else 0
    peak_share = (peak_units / total_items * 100.0) if total_items > 0 else 0.0

    return {
        "kpis": {
            "total_items": total_items,
            "unique_transactions": unique_transactions,
            "unique_products": unique_products,
            "avg_basket_size": avg_basket,
            "peak_10_14_units": peak_units,
            "peak_10_14_share_pct": peak_share,
            "abc_a_count": int((abc["abc_class"] == "A").sum()) if not abc.empty else 0,
            "abc_b_count": int((abc["abc_class"] == "B").sum()) if not abc.empty else 0,
            "abc_c_count": int((abc["abc_class"] == "C").sum()) if not abc.empty else 0,
        },
        "item_sales": item_sales,
        "abc": abc,
        "hourly": hourly,
        "weekday": weekday,
        "monthly": monthly,
        "missing_dates": missing_dates,
        "heatmap": heatmap,
        "baskets": baskets,
        "pairs": pairs,
        "weekend_summary": weekend_summary,
    }


def export_analysis_tables(summary: dict[str, Any], tables_dir: Path) -> None:
    """Export analytical summary tables to CSV."""
    tables_dir.mkdir(parents=True, exist_ok=True)
    summary["item_sales"].to_csv(tables_dir / "item_sales.csv", index=False)
    summary["hourly"].to_csv(tables_dir / "hourly_demand.csv", index=False)
    summary["weekday"].to_csv(tables_dir / "weekday_demand.csv", index=False)
    summary["abc"].to_csv(tables_dir / "abc_classification.csv", index=False)
    summary["monthly"].to_csv(tables_dir / "monthly_trends.csv", index=False)
    summary["pairs"].to_csv(tables_dir / "product_pairs.csv", index=False)

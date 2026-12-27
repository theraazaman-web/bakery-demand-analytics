"""High-resolution warm-neutral Matplotlib/Seaborn charts for Bakery Demand Analytics."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import seaborn as sns

PALETTE = {
    "bg": "#FAF7F2",
    "surface": "#FFFFFF",
    "charcoal": "#2B2A29",
    "caramel": "#C67D3B",
    "caramel_light": "#E3B27E",
    "taupe": "#8C7E74",
    "grid": "#EAE3D8",
}


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": PALETTE["bg"],
            "axes.facecolor": PALETTE["surface"],
            "axes.edgecolor": PALETTE["grid"],
            "axes.labelcolor": PALETTE["charcoal"],
            "xtick.color": PALETTE["charcoal"],
            "ytick.color": PALETTE["charcoal"],
            "text.color": PALETTE["charcoal"],
            "font.family": "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def generate_all_charts(summary: dict[str, Any], charts_dir: Path) -> list[Path]:
    """Generate and save all analytical charts to outputs/charts/."""
    _configure_style()
    charts_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # 1. Top 10 Products
    top10 = summary["item_sales"].head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=300)
    bars = ax.barh(top10["item"], top10["units"], color=PALETTE["caramel"])
    ax.set_title("Top 10 Best-Selling Products (Recorded Item Units)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Recorded Units Sold")
    ax.grid(axis="x", color=PALETTE["grid"], linestyle="--", alpha=0.8)
    ax.set_axisbelow(True)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 60, bar.get_y() + bar.get_height() / 2, f"{int(w):,}", va="center", fontsize=9)
    ax.set_xlim(0, top10["units"].max() * 1.15)
    fig.tight_layout()
    p1 = charts_dir / "top_products.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    saved.append(p1)

    # 2. Hourly Demand
    hourly = summary["hourly"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    colors = [
        PALETTE["caramel"] if h in (10, 11, 12, 13, 14) else PALETTE["taupe"]
        for h in hourly["hour"]
    ]
    ax.bar(hourly["hour"].astype(str), hourly["units"], color=colors, width=0.72)
    ax.set_title("Hourly Bakery Demand (Peak 10:00–14:59 Highlighted)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Recorded Item Units")
    ax.grid(axis="y", color=PALETTE["grid"], linestyle="--", alpha=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    p2 = charts_dir / "hourly_demand.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    saved.append(p2)

    # 3. Weekday Demand (Avg per recorded date + total)
    wd = summary["weekday"]
    fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=300)
    bars = ax.bar(wd["weekday"], wd["avg_units_per_date"], color=PALETTE["charcoal"], width=0.62)
    ax.set_title("Average Demand per Recorded Date by Weekday", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Average Units / Recorded Day")
    ax.grid(axis="y", color=PALETTE["grid"], linestyle="--", alpha=0.8)
    ax.set_axisbelow(True)
    for bar, total_u in zip(bars, wd["units"]):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 2,
            f"{h:.1f}\n({int(total_u):,})",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.set_ylim(0, wd["avg_units_per_date"].max() * 1.22)
    fig.tight_layout()
    p3 = charts_dir / "weekday_demand.png"
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    saved.append(p3)

    # 4. Monthly Trends
    monthly = summary["monthly"]
    fig, ax = plt.subplots(figsize=(9.2, 4.6), dpi=300)
    ax.plot(monthly["month"], monthly["units"], marker="o", color=PALETTE["caramel"], linewidth=2.5)
    for _, row in monthly.iterrows():
        label = f"{int(row['units']):,}" + ("*" if row["is_partial_month"] else "")
        ax.text(row["month"], row["units"] + 90, label, ha="center", fontsize=8.5)
    ax.set_title("Monthly Recorded Demand (* Partial Month)", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Recorded Item Units")
    ax.set_ylim(0, monthly["units"].max() * 1.18)
    ax.grid(axis="y", color=PALETTE["grid"], linestyle="--", alpha=0.8)
    fig.tight_layout()
    p4 = charts_dir / "monthly_trends.png"
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    saved.append(p4)

    # 5. Hour-by-Weekday Demand Heatmap
    heatmap = summary["heatmap"]
    fig, ax = plt.subplots(figsize=(11, 5), dpi=300)
    sns.heatmap(
        heatmap,
        cmap="YlOrBr",
        linewidths=0.5,
        linecolor=PALETTE["bg"],
        cbar_kws={"label": "Recorded Item Units"},
        ax=ax,
    )
    ax.set_title("Demand Heatmap by Weekday and Hour", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Weekday")
    fig.tight_layout()
    p5 = charts_dir / "demand_heatmap.png"
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    saved.append(p5)

    # 6. Basket Size Distribution
    baskets = summary["baskets"].head(8)
    fig, ax = plt.subplots(figsize=(8.8, 4.5), dpi=300)
    ax.bar(baskets["basket_size"].astype(str), baskets["transaction_count"], color=PALETTE["taupe"], width=0.65)
    ax.set_title("Basket Size Distribution (Items per Transaction)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Items in Basket")
    ax.set_ylabel("Transactions")
    ax.grid(axis="y", color=PALETTE["grid"], linestyle="--", alpha=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    p6 = charts_dir / "basket_size.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    saved.append(p6)

    # 7. ABC Pareto Analysis (Demand-based)
    abc = summary["abc"].head(30)
    fig, ax1 = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    bar_colors = [
        PALETTE["caramel"] if c == "A" else (PALETTE["caramel_light"] if c == "B" else PALETTE["taupe"])
        for c in abc["abc_class"]
    ]
    ax1.bar(abc["item"], abc["units"], color=bar_colors)
    ax1.set_ylabel("Recorded Units")
    ax1.tick_params(axis="x", rotation=60, labelsize=7.5)
    ax2 = ax1.twinx()
    ax2.plot(abc["item"], abc["cumulative_pct_unrounded"], color=PALETTE["charcoal"], marker=".", linewidth=2)
    ax2.axhline(80, color=PALETTE["caramel"], linestyle="--", linewidth=1)
    ax2.axhline(95, color=PALETTE["taupe"], linestyle=":", linewidth=1)
    ax2.set_ylabel("Cumulative Demand %")
    ax2.set_ylim(0, 105)
    ax1.set_title("Demand-Based ABC Inventory Prioritization (Top 30 Products)", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    p7 = charts_dir / "abc_analysis.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    saved.append(p7)

    return saved

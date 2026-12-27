"""End-to-end pipeline runner: download -> clean -> analyze -> export tables & charts."""

from __future__ import annotations

from pathlib import Path
import json

import pandas as pd

from src.analysis import compute_full_summary, export_analysis_tables
from src.data_cleaning import run_cleaning_pipeline
from src.download_data import download_breadbasket_csv, file_sha256
from src.visualization import generate_all_charts


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    raw_path = root / "data" / "raw" / "BreadBasket_DMS.csv"
    processed_path = root / "data" / "processed" / "cleaned_transactions.csv"
    tables_dir = root / "outputs" / "tables"
    charts_dir = root / "outputs" / "charts"

    download_breadbasket_csv(destination=raw_path)
    cleaning_report = run_cleaning_pipeline(raw_path, processed_path)

    cleaned_df = pd.read_csv(processed_path)
    summary = compute_full_summary(cleaned_df)
    export_analysis_tables(summary, tables_dir)
    charts = generate_all_charts(summary, charts_dir)

    print("=== Pipeline Verification Summary ===")
    print(f"Raw CSV SHA-256: {file_sha256(raw_path)}")
    print(f"Cleaning report: {cleaning_report}")
    print(f"KPIs: {json.dumps(summary['kpis'], indent=2)}")
    print(f"Missing dates check: {summary['missing_dates']}")
    print("Top 10 products:")
    print(summary["item_sales"].head(10).to_string(index=False))
    print("\nWeekday summary:")
    print(summary["weekday"].to_string(index=False))
    print("\nMonthly trends:")
    print(summary["monthly"].to_string(index=False))
    print("\nTop 10 market basket pairs:")
    print(summary["pairs"].head(10).to_string(index=False))
    print(f"\nGenerated {len(charts)} charts in {charts_dir}")


if __name__ == "__main__":
    main()

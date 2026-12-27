"""Data validation and analytical integrity tests for Bakery Demand Analytics."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import (  # noqa: E402
    classify_abc_unrounded,
    compute_abc_classification,
    compute_full_summary,
    compute_market_basket_pairs,
)
from src.data_cleaning import clean_transactions  # noqa: E402


def test_nullable_string_handles_nulls_blanks_and_none_without_nan_literal() -> None:
    raw = pd.DataFrame(
        {
            "Date": ["2016-10-30", "2016-10-30", "2016-10-30", "2016-10-30", "2016-10-30"],
            "Time": ["10:00:00", "10:01:00", "10:02:00", "10:03:00", "10:03:00"],
            "Transaction": [1, 2, 3, 4, 4],
            "Item": [None, "   ", "NONE", "Coffee", "Coffee"],
        }
    )
    cleaned, report = clean_transactions(raw)
    assert report.null_item_rows == 1
    assert report.blank_item_rows == 1
    assert report.none_item_rows == 1
    # Repeated 'Coffee' lines inside transaction 4 must be preserved
    assert report.cleaned_rows == 2
    assert "nan" not in cleaned["Item"].str.lower().tolist()


def test_abc_uses_unrounded_cumulative_percentage() -> None:
    # Item 1 = 80.04% -> unrounded > 80% so should be B, even if rounded-down would seem 80.0
    assert classify_abc_unrounded(80.0) == "A"
    assert classify_abc_unrounded(80.04) == "B"
    assert classify_abc_unrounded(95.0) == "B"
    assert classify_abc_unrounded(95.01) == "C"


def test_market_basket_pairs_deduplicates_within_transaction() -> None:
    df = pd.DataFrame(
        {
            "Transaction": [1, 1, 1, 2, 2],
            "Item": ["Coffee", "Coffee", "Bread", "Coffee", "Bread"],
        }
    )
    pairs = compute_market_basket_pairs(df, top_n=5)
    assert len(pairs) == 1
    assert pairs.iloc[0]["pair"] == "Bread + Coffee"
    assert pairs.iloc[0]["transactions"] == 2


def test_reconciliation_on_processed_dataset_if_present() -> None:
    processed = PROJECT_ROOT / "data" / "processed" / "cleaned_transactions.csv"
    if not processed.exists():
        return
    df = pd.read_csv(processed)
    summary = compute_full_summary(df)
    total = summary["kpis"]["total_items"]
    assert summary["item_sales"]["units"].sum() == total
    assert summary["hourly"]["units"].sum() == total
    assert summary["weekday"]["units"].sum() == total
    assert summary["monthly"]["units"].sum() == total

    abc = compute_abc_classification(df)
    assert len(abc) == summary["kpis"]["unique_products"]

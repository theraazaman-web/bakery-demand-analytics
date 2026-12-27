"""Data inspection, cleaning, and feature engineering for BreadBasket_DMS.csv."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re

import pandas as pd

WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


@dataclass
class CleaningReport:
    raw_rows: int
    null_item_rows: int
    blank_item_rows: int
    none_item_rows: int
    invalid_datetime_rows: int
    cleaned_rows: int
    unique_transactions: int
    unique_products_raw_non_none: int
    unique_products_cleaned: int
    standardized_name_changes: dict[str, str] = field(default_factory=dict)
    date_min: str = ""
    date_max: str = ""


def _standardize_item_name(name: str) -> str:
    """Collapse extra whitespace while preserving meaningful product casing."""
    collapsed = re.sub(r"\s+", " ", name.strip())
    return collapsed


def _assign_time_period(hour: int) -> str:
    if hour < 8:
        return "Early Morning (00:00–07:59)"
    if hour < 11:
        return "Morning (08:00–10:59)"
    if hour < 15:
        return "Midday Peak (11:00–14:59)"
    if hour < 18:
        return "Afternoon (15:00–17:59)"
    return "Evening (18:00–23:59)"


def clean_transactions(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Clean raw BreadBasket transactions without dropping valid repeated lines.

    Uses Pandas nullable string dtype so missing values never become literal "nan".
    """
    df = raw_df.copy()
    raw_rows = len(df)

    # Normalize column names if needed
    df.columns = [str(c).strip() for c in df.columns]
    required = {"Date", "Time", "Transaction", "Item"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing expected columns: {sorted(missing_cols)}")

    # Use Pandas nullable string dtype (NOT .astype(str))
    item_series = df["Item"].astype("string")
    null_mask = item_series.isna()
    null_item_rows = int(null_mask.sum())

    stripped = item_series.str.strip()
    blank_mask = (~null_mask) & (stripped == "")
    blank_item_rows = int(blank_mask.sum())

    none_mask = (~null_mask) & (~blank_mask) & (stripped.str.upper() == "NONE")
    none_item_rows = int(none_mask.sum())

    valid_item_mask = (~null_mask) & (~blank_mask) & (~none_mask)
    df = df.loc[valid_item_mask].copy()
    df["Item_raw"] = stripped.loc[valid_item_mask]

    unique_products_raw_non_none = int(df["Item_raw"].nunique())

    # Standardize whitespace and detect case-variant duplicates safely
    df["Item_ws"] = df["Item_raw"].map(_standardize_item_name)
    df["Item_lower"] = df["Item_ws"].str.lower()
    # Map lowercase variants to the most frequent observed form
    freq_by_lower = (
        df.groupby(["Item_lower", "Item_ws"], dropna=True)
        .size()
        .reset_index(name="cnt")
        .sort_values(["cnt", "Item_ws"], ascending=[False, True])
    )
    canonical_map: dict[str, str] = {}
    for _, row in freq_by_lower.iterrows():
        key = str(row["Item_lower"])
        if key not in canonical_map:
            canonical_map[key] = str(row["Item_ws"])

    df["Item"] = df["Item_lower"].map(canonical_map).astype("string")

    changes: dict[str, str] = {}
    for raw_val, clean_val in zip(df["Item_raw"], df["Item"]):
        if raw_val != clean_val:
            changes[str(raw_val)] = str(clean_val)

    # Parse Date and Time cleanly
    date_str = df["Date"].astype("string").str.strip()
    time_str = df["Time"].astype("string").str.strip()
    df["datetime"] = pd.to_datetime(date_str + " " + time_str, errors="coerce")

    invalid_datetime_rows = int(df["datetime"].isna().sum())
    df = df.loc[df["datetime"].notna()].copy()

    df["Transaction"] = pd.to_numeric(df["Transaction"], errors="coerce")
    df = df.loc[df["Transaction"].notna()].copy()
    df["Transaction"] = df["Transaction"].astype("int64")

    # Feature engineering (preserve repeated item lines inside same transaction!)
    df["date"] = df["datetime"].dt.strftime("%Y-%m-%d").astype("string")
    df["hour"] = df["datetime"].dt.hour.astype("int64")
    df["weekday"] = pd.Categorical(
        df["datetime"].dt.day_name(),
        categories=WEEKDAY_ORDER,
        ordered=True,
    )
    df["month"] = df["datetime"].dt.strftime("%Y-%m").astype("string")
    df["is_weekend"] = df["weekday"].isin(["Saturday", "Sunday"])
    df["day_type"] = df["is_weekend"].map({True: "Weekend", False: "Weekday"}).astype("string")
    df["time_period"] = df["hour"].map(_assign_time_period).astype("string")

    cols = [
        "Transaction",
        "Item",
        "datetime",
        "date",
        "Time",
        "hour",
        "weekday",
        "month",
        "is_weekend",
        "day_type",
        "time_period",
    ]
    cleaned = df[cols].rename(columns={"Time": "time"}).reset_index(drop=True)

    report = CleaningReport(
        raw_rows=raw_rows,
        null_item_rows=null_item_rows,
        blank_item_rows=blank_item_rows,
        none_item_rows=none_item_rows,
        invalid_datetime_rows=invalid_datetime_rows,
        cleaned_rows=len(cleaned),
        unique_transactions=int(cleaned["Transaction"].nunique()),
        unique_products_raw_non_none=unique_products_raw_non_none,
        unique_products_cleaned=int(cleaned["Item"].nunique()),
        standardized_name_changes=changes,
        date_min=str(cleaned["date"].min()) if len(cleaned) else "",
        date_max=str(cleaned["date"].max()) if len(cleaned) else "",
    )
    return cleaned, report


def run_cleaning_pipeline(raw_path: Path, processed_path: Path) -> CleaningReport:
    """Load raw CSV, clean transactions, save cleaned CSV, and return report."""
    raw_df = pd.read_csv(raw_path, dtype={"Date": "string", "Time": "string", "Item": "string"})
    cleaned_df, report = clean_transactions(raw_df)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(processed_path, index=False)
    return report


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    raw_csv = root / "data" / "raw" / "BreadBasket_DMS.csv"
    out_csv = root / "data" / "processed" / "cleaned_transactions.csv"
    rep = run_cleaning_pipeline(raw_csv, out_csv)
    print(rep)

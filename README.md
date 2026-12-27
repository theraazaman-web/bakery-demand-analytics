# Bakery Demand & Inventory Analytics

End-to-end retail demand analytics project using Python, Pandas, Matplotlib, Seaborn, Plotly, Jupyter Notebook, Pytest, and an interactive Apple-inspired Streamlit dashboard.

---

## Project Overview

This portfolio project analyzes historical point-of-sale transaction records from **The Bread Basket** bakery in Edinburgh (`2016-10-30` to `2017-04-09`) to uncover product demand rankings, peak operating hours, weekday and monthly patterns, basket co-purchases, and demand-based **ABC inventory monitoring priorities**.

> **Important Distinction:** The source dataset records `Date`, `Time`, `Transaction`, and `Item` only. It contains **no prices, costs, profit margins, waste logs, or physical inventory counts**. Each item line is analyzed strictly as a unit-demand proxy.

---

## Business Objectives

- Identify the highest-demand bakery and beverage SKUs.
- Pinpoint peak operating hours and day-of-week demand patterns for staffing and batch planning.
- Classify products into **A / B / C** monitoring tiers using unrounded cumulative demand percentages (`80%` / `95%` cutoffs).
- Discover frequently co-purchased product pairs across distinct transactions.
- Deliver an interactive, filterable Streamlit dashboard alongside reproducible Python scripts and a documented Jupyter notebook.

---

## Dataset & Provenance

- **Source CSV:** [`BreadBasket_DMS.csv`](https://raw.githubusercontent.com/prasertcbs/basic-dataset/master/BreadBasket_DMS.csv)
- **Original Kaggle Reference:** [Transactions from a Bakery](https://www.kaggle.com/datasets/sulmansarwar/transactions-from-a-bakery)
- **License Note:** The MIT `LICENSE` in this repository applies strictly to original code and documentation, **not** to third-party dataset files (raw and processed CSVs are excluded in `.gitignore`).

---

## Verified Findings

| Metric | Verified Result |
|---|---:|
| Raw CSV rows | 21,293 |
| Removed `Item = NONE` rows | 786 |
| Cleaned item-demand records | 20,507 |
| Unique transactions | 9,465 |
| Unique products | 94 |
| Average basket size | 2.17 items/tx |
| Date span (`159` active / `162` calendar days) | 2016-10-30 to 2017-04-09 |
| Missing dates in span | 2016-12-25, 2016-12-26, 2017-01-02 |
| Peak 5-hour window (`10:00–14:59`) | 13,879 units (67.68%) |
| ABC Tiers (unrounded cumulative %) | 13 A · 16 B · 65 C |

- **Top 5 Products:** `Coffee` (5,471 · 26.68%), `Bread` (3,325 · 16.21%), `Tea` (1,435 · 7.00%), `Cake` (1,025 · 5.00%), `Pastry` (856 · 4.17%).
- **Busiest Day:** `Saturday` (`4,605` total units; `200.2` units per recorded date vs. `100.9` on Wednesday).
- **Top Co-Purchased Pairs (distinct transactions):** `Bread + Coffee` (852 · 9.00%), `Cake + Coffee` (518 · 5.47%), `Coffee + Tea` (472 · 4.99%), `Coffee + Pastry` (450 · 4.75%).

*Note on cleaning & benchmark checks:* Using Pandas nullable `string` dtype prevents missing values from turning into literal `"nan"` strings; whitespace/case standardization produced `0` duplicate-case merges (`94` unique products); repeated item lines inside the same transaction were preserved.

---

## Dashboard Preview

![Bread Basket Analytics Streamlit Dashboard](assets/dashboard_preview.png)

---

## Folder Structure

```text
bakery-demand-analytics/
├── data/
│   ├── raw/                 # BreadBasket_DMS.csv (downloaded via script)
│   └── processed/           # cleaned_transactions.csv
├── notebooks/
│   └── bakery_analysis.ipynb
├── src/
│   ├── __init__.py
│   ├── download_data.py
│   ├── data_cleaning.py
│   ├── analysis.py
│   ├── visualization.py
│   └── run_pipeline.py
├── dashboard/
│   └── app.py
├── outputs/
│   ├── charts/              # High-res PNG charts
│   └── tables/              # Exported CSV summary tables
├── tests/
│   └── test_analysis.py
├── assets/
│   └── dashboard_preview.png
├── reports/
│   └── business_insights.md
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Installation & Usage

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 3. Download data, clean, run analysis, and generate charts & CSVs
python -m src.run_pipeline

# 4. Run automated tests
python -m pytest -v

# 5. Open or execute the Jupyter notebook
jupyter notebook notebooks/bakery_analysis.ipynb

# 6. Launch the interactive Streamlit dashboard
streamlit run dashboard/app.py
```

---

## Limitations & Future Improvements

- **Limitations:** No unit prices, COGS, profit margins, waste logs, or stock-on-hand counts exist in the dataset; October 2016 and April 2017 are partial months.
- **Future Work:** Integrate SKU unit pricing and ingredient costs to upgrade Demand ABC to Profit/Revenue ABC, and pair daily demand with batch waste logs to optimize prep targets.

---

## Author

**Aman Raj** — BCA Data Science

# Business Insights Report — The Bread Basket (Edinburgh, 2016–2017)

> **Scope Notice:** This report analyzes historical point-of-sale item lines (`BreadBasket_DMS.csv`) as unit-demand proxies (`1 line = 1 unit`). The dataset contains **no prices, COGS, profit margins, waste logs, or inventory-on-hand counts**. All conclusions apply strictly to unit demand and transaction patterns, not financial profitability.

## 1. Dataset & Cleaning Verification

- **Raw records:** `21,293`
- **Removed `Item = NONE` rows:** `786` (`0` null items, `0` blank strings, `0` invalid timestamps)
- **Cleaned item-demand records:** `20,507`
- **Unique transactions:** `9,465`
- **Unique products:** `94`
- **Average basket size:** `2.17` items per transaction (`2.1666`)
- **Date range:** `2016-10-30` to `2017-04-09` (`159` recorded days out of `162` calendar days; missing dates: `2016-12-25`, `2016-12-26`, `2017-01-02`).

## 2. Product Demand & ABC Inventory Prioritization

Using **unrounded cumulative demand percentages** (`<= 80%` A, `> 80%–95%` B, `> 95%` C):

- **A-Class (13 products, 78.61% cumulative demand):** Led by **Coffee** (`5,471` units, `26.68%`), **Bread** (`3,325`, `16.21%`), **Tea** (`1,435`, `7.00%`), **Cake** (`1,025`, `5.00%`), **Pastry** (`856`, `4.17%`), **Sandwich** (`771`, `3.76%`), **Medialuna** (`616`, `3.00%`), **Hot chocolate** (`590`, `2.88%`), **Cookies** (`540`, `2.63%`), **Brownie** (`379`, `1.85%`), **Farm House** (`374`, `1.82%`), **Muffin** (`370`, `1.80%`), and **Alfajores** (`369`, `1.80%`).
- **B-Class (16 products):** Moderate-volume items starting with **Juice** (`369` units, crossing cumulative demand to `80.4116%`).
- **C-Class (65 products):** Long-tail and seasonal items representing the final `5%` of unit demand.

**Operational Recommendation:** Prioritize daily replenishment checks, batch scheduling, and stockout prevention on the **13 A-class items**, particularly Coffee and Bread which together account for `42.89%` of all recorded demand.

## 3. Temporal & Staffing Insights

- **Peak Operating Hours:** Demand concentrates heavily between **10:00 and 14:59** (`13,879` units, **`67.68%`** of total demand), peaking at **11:00–11:59** (`3,102` units, `15.13%`) and **12:00–12:59** (`2,854` units, `13.92%`).
- **Weekday Concentration:** **Saturday** has both the highest total demand (`4,605` units, `22.46%`) and highest average daily volume (`200.2` units/recorded day across `23` Saturdays), nearly double **Wednesday** (`100.9` units/recorded day). **Monday** has only `21` recorded dates (including holidays), reinforcing the need to track per-recorded-day averages rather than raw totals alone.
- **Monthly Seasonality Caveat:** `2016-10` (`2` days), `2016-12` (`29` days), `2017-01` (`30` days), and `2017-04` (`9` days) are partial months. Among complete calendar months, `2016-11` (`4,436` units) was busiest.

## 4. Market Basket Co-Purchase Patterns

Across `9,465` distinct transactions:

- **Bread + Coffee:** `852` transactions (`9.00%` of all baskets)
- **Cake + Coffee:** `518` transactions (`5.47%`)
- **Coffee + Tea:** `472` transactions (`4.99%`)
- **Coffee + Pastry:** `450` transactions (`4.75%`)
- **Coffee + Sandwich:** `362` transactions (`3.82%`)

**Recommendation:** Display paired pastry/cake selections adjacent to espresso service during the `10:00–14:59` window and evaluate morning/midday coffee-plus-baked-item bundle promotions (once unit pricing and margin data are collected).

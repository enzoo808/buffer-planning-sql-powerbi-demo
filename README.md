# Buffer Gap & Stoppage Analytics Demo — SQL + Power BI

A small end-to-end analytics project demonstrating SQL querying and Power BI dashboarding, built around the same problem as my Industrial Engineering graduation project: reducing production buffer/safety-stock gaps and planning time through data-driven optimization.

> **Note on the data:** This project uses a **synthetic (fabricated) dataset**, not proprietary company data. It is modeled after the structure and results of my actual graduation project (multi-period production planning optimization at a TV mainboard line) to demonstrate SQL and Power BI skills without exposing confidential information. See `generate_data.py` for the full generation logic.

## Project Structure

```
├── generate_data.py                      # Generates the synthetic dataset -> buffer_planning.db
├── buffer_planning.db                    # SQLite database (4 tables, ~1,800 rows)
├── queries.sql                           # 7 analytical SQL queries (JOIN, GROUP BY, CTE/subqueries)
├── monthly_buffer_gap_trend.csv          # Query 1 export, used in Power BI
├── line_stoppage_summary.csv             # Query 3 export, used in Power BI
├── planning_duration_comparison.csv      # Query 5 export, used in Power BI
├── monthly_stoppage_by_line.csv          # Query 7 export
└── sorgu1–7_*.png, powerbi_*.png         # SQL query results + Power BI dashboard (repo root)
```

## Dataset

Four related tables simulate one year of production data (Aug 2025 – Jul 2026), split into a **"manual planning"** period and an **"optimized model"** period (cutover: Feb 2026), mirroring the before/after story of the graduation project:

- `production_lines` — 4 production lines (OTD, MD, TA, Final Assembly)
- `buffer_levels` — daily target vs. actual buffer levels per line
- `stoppage_events` — random stoppage events by line and stage
- `planning_sessions` — weekly planning session durations

## SQL Queries (`queries.sql`)

| # | Query | Technique | Result |
|---|-------|-----------|--------|
| 1 | Monthly average buffer gap trend | `GROUP BY`, `strftime` | Gap drops from ~24 to ~5–6 after cutover |
| 2 | Manual vs. optimized period comparison | `GROUP BY`, `AVG` | 23.45 → 5.44 avg buffer gap |
| 3 | Stoppage summary by line | `JOIN`, `GROUP BY` | Per-line stoppage count & duration |
| 4 | Stoppage by process stage | `WHERE`, `GROUP BY`, `ORDER BY` | Manual Assembly stage has the most downtime |
| 5 | Planning duration comparison | `GROUP BY`, `AVG/MIN/MAX` | 418 min (manual) → 20 min (optimized) |
| 6 | % improvement calculation | `WITH` (CTE), correlated subqueries | ~77% reduction in average buffer gap |
| 7 | Monthly stoppage count by line | `JOIN`, `GROUP BY` | Time series feed for Power BI |

See the `sorgu1`–`sorgu7` PNG files in this repository for the executed results of each query in DB Browser for SQLite.

## Power BI Dashboard

Three visuals built from the query exports:

1. **Buffer Gap Trend (line chart)** — monthly average buffer gap, manual vs. optimized period
2. **Stoppage Duration by Line (clustered column chart)** — total stoppage minutes per line, manual vs. optimized
3. **Planning Duration Comparison (table)** — average/min/max planning session duration by method

![Power BI Dashboard](powerbi_dashboard_final.png)

## Tools Used

- **SQLite** + **DB Browser for SQLite** — database creation and query execution
- **Python** (pandas, numpy) — synthetic data generation
- **Power BI Desktop** — dashboard and visualization

## Background

This project's structure mirrors my actual graduation project at Yıldız Technical University: *"Buffer-Feasible Multi-Period Production Planning Optimization and Decision Support System"*, which achieved a 64.2% buffer gap reduction, 92.1% stoppage reduction, and 96% planning time reduction using OR-Tools CP-SAT + PuLP/CBC. This demo translates that same before/after narrative into a SQL + Power BI analytics format.

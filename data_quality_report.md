# Data Quality Report

**Project:** D2C Customer Churn Intelligence (Part 1)  
**Snapshot date:** 2025-09-30  
**Customers in scope:** 2,400  
**Analysis run:** Pre-snapshot feature window for orders; post-snapshot orders used only for label context.

## Summary Table

| Dataset | Rows | Missing fields | Key issues |
|---------|------|----------------|------------|
| `customers.csv` | 2,400 | `loyalty_tier` (57.8%), `skin_type` (16.7%) | Large share not enrolled in loyalty; skin type optional at signup |
| `orders.csv` | 10,009 (8,137 pre-snapshot) | `rating` (58 rows pre-snapshot) | 12 `_DUP` order IDs; 4 gross_amount outliers > ₹10,000; 1,872 post-snapshot rows (leakage risk if used as features) |
| `support_tickets.csv` | 1,921 | None | Not all customers have tickets (~20% of customers with ≥1 ticket); no tickets after snapshot |
| `web_events_snapshot.csv` | 2,400 | None | 2 duplicate `session_id`-like pattern not present; one row per customer for 30d activity |
| `churn_labels.csv` | 2,400 | None | **47.0%** churn rate (`churn_next_60d=1`); class imbalance moderate |
| `intervention_history.csv` | 2,400 | None | 41% received `none` as last campaign; cost 0–40 INR |

## Join & integrity checks

| Check | Result |
|-------|--------|
| Duplicate `customer_id` in customers | **0** |
| Duplicate `order_id` in orders | **0** (12 intentional `_DUP` suffix rows) |
| Orders with no matching customer | **0** |
| Orders before customer `signup_date` | **0** |
| Tickets after snapshot date | **0** |

## Distribution notes

- **Churn:** 1,127 churned (47.0%) vs 1,273 retained (53.0%) in the 60-day window after 2025-09-30.
- **Order frequency (pre-snapshot):** Median **3** orders per customer; long tail clipped at 20 in charts.
- **Monetary:** 99th percentile pre-snapshot `gross_amount` = **₹2,342.97**; 4 orders exceed ₹10,000 (treat or cap in later parts).
- **Post-snapshot orders:** **1,872** rows with `order_date > 2025-09-30` — required for label construction, **must not** be used as model features.

## Leakage risk columns

| Source | Column / rows | Risk | Recommendation |
|--------|----------------|------|----------------|
| `orders.csv` | `order_date` > 2025-09-30 | Future purchases reveal churn outcome | Filter to `order_date <= snapshot` for all feature engineering |
| `churn_labels.csv` | `churn_next_60d` | Direct target | Use only as label, never as feature |
| `rfm_modeling_snapshot.csv` | `churn_next_60d`, `split` | Target and split metadata | Exclude from feature matrix in Part 3 |
| `intervention_history.csv` | Campaign fields after snapshot | None observed pre-snapshot | Safe for descriptive EDA; document timing if used in Part 2 |

## Recommended treatment (before modeling)

1. **Orders:** Build all behavioral features from **pre-snapshot** orders only; drop or deduplicate the 12 `_DUP` rows after business rules are documented.
2. **Customers:** Keep `loyalty_tier` and `skin_type` nulls; add explicit “Unknown” category or missing indicators instead of mean imputation.
3. **Ratings:** For averages, exclude null `rating` (58 pre-snapshot rows); do not impute with global mean without justification.
4. **Outliers:** Winsorize or cap `gross_amount` at 99th percentile (₹2,343) or investigate the 4 extreme orders manually.
5. **Web activity:** Use `web_events_snapshot.csv` as-is (already scoped to 30 days ending on snapshot).

## Charts produced

See `charts/` folder: churn distribution, order frequency, spend by churn, support tickets, monthly volume, return rate, and recency vs churn.

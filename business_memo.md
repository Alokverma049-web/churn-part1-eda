# Business Memo: Pre-Campaign Data Intelligence

**To:** Product, Marketing, Customer Support  
**From:** Analytics (Part 1 EDA)  
**Re:** Evidence before launching retention campaigns  
**Data:** 2,400 customers · snapshot 2025-09-30 · 60-day churn window

## Executive summary

Roughly **half of the base (47.0%, n=1,127)** is labeled as churned—no purchase between 2025-10-01 and 2025-11-29. The strongest actionable signals are **purchase recency**, **low recent web engagement**, and **single-category purchasing**. Support volume alone is **not** a simple churn driver in this snapshot: retained customers average **0.85** tickets vs **0.74** for churned; however, customers with **zero web sessions in the last 30 days** show **66.3%** churn vs **45.3%** for active visitors.

## What the data shows

### 1. Recency is the primary cliff

Customers who churned had not ordered for a mean of **135 days** before snapshot, vs **45 days** for retained customers (`charts/07_recency_vs_churn.png`). Marketing and CRM should treat **60–90 days without purchase** as the highest-priority outreach window—aligned with the modeled 60-day forward churn definition.

### 2. Digital silence predicts churn

**66.3%** of customers with **0 sessions** in the last 30 days churned, compared with **45.3%** when `sessions_30d ≥ 1`. Re-engagement (email, app push, cart recovery) should target inactive browsers before discounting loyal multi-session shoppers.

### 3. Single-category buyers are slightly more fragile

**50.4%** churn among customers who bought from only one product category (pre-snapshot) vs **45.2%** for those with two or more categories. Cross-category bundles and education content are retention levers, not only promotions.

### 4. Support and quality themes to fix first

Among customers who opened tickets, issue types with the highest associated churn rates include **product_reaction (44.8%)**, **wrong_item (44.6%)**, and **payment_issue (44.0%)**. Operations should reduce repeat defects and payment friction before scaling blanket discount campaigns.

### 5. Discount depth is a weak standalone signal

Above-median average discount on pre-snapshot orders: **48.3%** churn vs **45.6%** below median—difference is modest. Heavy discounting may attract price-sensitive buyers but is not the dominant separator in this cohort.

## What to investigate before launch

1. **Root-cause on product_reaction and wrong_item tickets** — Are specific SKUs or fulfillment lanes driving both tickets and churn?
2. **Recency-based playbooks** — Pilot win-back for customers at 45–90 days since last order; measure lift vs. broad 10% off coupons.
3. **Web re-activation** — Test cart-abandon and “last visit 14+ days ago” journeys using `last_visit_days_ago` and `abandoned_carts_30d`.
4. **Data hygiene** — Confirm deduplication rules for 12 `_DUP` orders and cap or review four orders above ₹10,000 before CLV-based prioritization in Part 2.
5. **Leakage discipline** — Ensure no analyst or model uses the **1,872 post-snapshot orders** as inputs; they exist only to define `churn_next_60d`.

## Suggested prioritization (no model yet)

| Priority | Segment signal | Suggested action |
|----------|----------------|------------------|
| P1 | Recency > 90 days + 0 web sessions | Personal outreach + category recommendation |
| P2 | Single-category + high return rate | Quality review + exchange policy communication |
| P3 | Recent purchasers with negative ticket sentiment | Proactive service recovery before discount |

---

*Figures and customer-level examples are in `eda_audit.ipynb` and `charts/`. Part 2 should layer RFM segments and budget constraints on these findings.*

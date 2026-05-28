# churn-part1-eda

**Part 1 — Data Audit, EDA & Business Understanding** for the D2C Customer Churn Intelligence & Retention API capstone.

Guide reference: [Customer Churn API Guide](https://use.ai/share/eda73ff2-e939-49b0-ad37-b2143feafc56)

## Contents

| File | Purpose |
|------|---------|
| `eda_audit.ipynb` | Interactive audit, EDA, and five churn hypotheses |
| `data_quality_report.md` | Missing values, joins, leakage, and treatment plan |
| `business_memo.md` | Stakeholder summary with dataset-backed priorities |
| `charts/` | Six+ saved visualizations |
| `data/` | Raw capstone CSVs and `DATA_DICTIONARY.md` |
| `part1_analysis.py` | Regenerates charts and `part1_metrics.json` |

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

## Run

```bash
# Regenerate charts + metrics
python part1_analysis.py

# Or open the notebook
jupyter notebook eda_audit.ipynb
```

## Data

Snapshot date: **2025-09-30**. Target: `churn_next_60d` in `data/churn_labels.csv`.

**Leakage rule:** Use only orders with `order_date <= 2025-09-30` when engineering features. Post-snapshot orders are for label construction only.

## Outputs (Part 1 checklist)

- [x] `eda_audit.ipynb`
- [x] `data_quality_report.md`
- [x] `business_memo.md`
- [x] 7 charts in `charts/` (churn, frequency, revenue, tickets, monthly trend, returns, recency)

## Repository links (full capstone)

1. Part 1 — this repo  
2. Part 2 — RFM segmentation (`churn-part2-rfm`)  
3. Part 3 — churn model (`churn-part3-model`)  
4. Part 4 — FastAPI service (`churn-part4-api`)

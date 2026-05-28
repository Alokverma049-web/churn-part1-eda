"""Generate eda_audit.ipynb from Part 1 workflow."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

cells = [
    (
        "markdown",
        "# Part 1: Data Audit, EDA & Business Understanding\n\n"
        "D2C personal-care churn capstone. Snapshot date: **2025-09-30**. "
        "Target: `churn_next_60d` (no purchase in the 60 days after snapshot).\n\n"
        "See `data/DATA_DICTIONARY.md` for column definitions and leakage rules.",
    ),
    (
        "code",
        "import pandas as pd\nimport numpy as np\nimport matplotlib.pyplot as plt\nimport seaborn as sns\nfrom pathlib import Path\n\nROOT = Path('.')\nDATA = ROOT / 'data'\nCHARTS = ROOT / 'charts'\nCHARTS.mkdir(exist_ok=True)\nSNAPSHOT = pd.Timestamp('2025-09-30')\nsns.set_theme(style='whitegrid')",
    ),
    ("markdown", "## 1. Load raw datasets"),
    (
        "code",
        "customers = pd.read_csv(DATA / 'customers.csv', parse_dates=['signup_date'])\n"
        "orders = pd.read_csv(DATA / 'orders.csv', parse_dates=['order_date'])\n"
        "tickets = pd.read_csv(DATA / 'support_tickets.csv', parse_dates=['ticket_date'])\n"
        "web = pd.read_csv(DATA / 'web_events_snapshot.csv', parse_dates=['snapshot_date'])\n"
        "labels = pd.read_csv(DATA / 'churn_labels.csv', parse_dates=['snapshot_date'])\n"
        "interventions = pd.read_csv(DATA / 'intervention_history.csv', parse_dates=['snapshot_date'])\n"
        "orders_pre = orders[orders['order_date'] <= SNAPSHOT].copy()\n"
        "print('customers', customers.shape, '| orders (all)', orders.shape, '| pre-snapshot', orders_pre.shape)",
    ),
    ("markdown", "## 2. Schema inspection"),
    (
        "code",
        "for name, df in [('customers', customers), ('orders', orders), ('tickets', tickets),\n"
        "                 ('web', web), ('labels', labels), ('interventions', interventions)]:\n"
        "    print('=' * 50, name, df.shape)\n"
        "    display(df.dtypes.to_frame('dtype'))\n"
        "    display(df.head(2))",
    ),
    ("markdown", "## 3. Data quality checks"),
    (
        "code",
        "def quality_report(df, name):\n"
        "    report = pd.DataFrame({\n"
        "        'missing_count': df.isnull().sum(),\n"
        "        'missing_pct': (df.isnull().sum() / len(df) * 100).round(2),\n"
        "        'unique_values': df.nunique(),\n"
        "        'dtype': df.dtypes.astype(str),\n"
        "    })\n"
        "    issues = report[report['missing_count'] > 0]\n"
        "    print(f'--- {name} ---')\n"
        "    display(issues if len(issues) else 'No missing values')\n"
        "    return report\n\n"
        "reports = {n: quality_report(d, n) for n, d in [\n"
        "    ('customers', customers), ('orders', orders), ('tickets', tickets),\n"
        "    ('web', web), ('labels', labels), ('interventions', interventions)]}",
    ),
    (
        "code",
        "print('Duplicate customer_id:', customers['customer_id'].duplicated().sum())\n"
        "print('Duplicate order_id:', orders['order_id'].duplicated().sum())\n"
        "print('Orders with _DUP suffix:', orders['order_id'].str.endswith('_DUP').sum())\n"
        "orphan = orders[~orders['customer_id'].isin(customers['customer_id'])]\n"
        "print('Orders without customer match:', len(orphan))\n"
        "post_orders = orders[orders['order_date'] > SNAPSHOT]\n"
        "print('Post-snapshot orders (label window only):', len(post_orders))",
    ),
    ("markdown", "## 4. Exploratory analysis & charts"),
    (
        "code",
        "!python part1_analysis.py",
    ),
    ("markdown", "## 5. Churn-risk hypotheses (evidence-based)"),
    (
        "code",
        "import json\nmetrics = json.loads((ROOT / 'part1_metrics.json').read_text())\nmetrics",
    ),
    (
        "markdown",
        "### H1 — Support ticket volume\n"
        "Churned customers average **{h1_churned_tickets}** tickets vs **{h1_retained_tickets}** for retained. "
        "Customers with **≥3 tickets** show **{churn_3plus_tickets:.1%}** churn vs **{churn_under3_tickets:.1%}** with fewer tickets "
        "(see `charts/04_support_tickets_by_churn.png`). High ticket counts may reflect engaged complainers who still convert.\n\n"
        "### H2 — Purchase recency\n"
        "Mean recency (days since last pre-snapshot order): churned **{recency_churned}** vs retained **{recency_retained}** "
        "(`charts/07_recency_vs_churn.png`). Inactivity beyond ~90 days aligns with the 60-day forward churn window.\n\n"
        "### H3 — Category diversity\n"
        "Single-category buyers: **{single_cat_churn:.1%}** churn vs **{multi_cat_churn:.1%}** for ≥2 categories.\n\n"
        "### H4 — Discount depth\n"
        "Above-median average discount: **{churn_high_disc:.1%}** churn vs **{churn_low_disc:.1%}** below median.\n\n"
        "### H5 — Web inactivity (30d)\n"
        "Zero sessions in last 30 days: **{churn_inactive_web:.1%}** churn vs **{churn_active_web:.1%}** with ≥1 session.",
    ),
]

# Fill hypothesis markdown with metrics after loading
metrics = json.loads((ROOT / "part1_metrics.json").read_text())
for i, (ctype, src) in enumerate(cells):
    if ctype == "markdown" and "{h1_churned_tickets}" in src:
        m = metrics.copy()
        for k in ("churn_3plus_tickets", "churn_under3_tickets", "single_cat_churn",
                  "multi_cat_churn", "churn_high_disc", "churn_low_disc",
                  "churn_inactive_web", "churn_active_web"):
            m[k] = metrics[k] * 100
        cells[i] = ("markdown", src.format(**m))

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    },
    "cells": [
        {"cell_type": t, "metadata": {}, "source": [s], "outputs": []}
        if t == "markdown"
        else {
            "cell_type": "code",
            "metadata": {},
            "source": [s],
            "outputs": [],
            "execution_count": None,
        }
        for t, s in cells
    ],
}

(ROOT / "eda_audit.ipynb").write_text(json.dumps(nb, indent=1), encoding="utf-8")
print("Wrote eda_audit.ipynb")

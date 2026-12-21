# Beijing Housing Data Analysis

A Python data-preparation and exploratory analysis project addressing missing values, inconsistent formats, outliers and geographic features in housing transaction data.

## What it demonstrates

- Drops unused identifiers; imputes days on market (DOM) from the mode and handles incomplete elevator/subway fields.
- Parses numeric columns, construction years and numeric floor values; rejects invalid coordinates and nonpositive areas/prices.
- Removes price outliers using the 1.5 × IQR rule.
- Calculates great-circle distance to central Beijing and a unit-price feature based on the input price scale.
- Visualizes price distributions, distance versus unit price and elevator availability; comparisons are descriptive, not causal.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python -m unittest -v
```

The default input, `data/demo.csv`, is synthetic. Committed plots do not represent real Beijing property market findings.

![Synthetic housing patterns](outputs/housing_patterns.png)

![Synthetic elevator comparison](outputs/elevator_comparison.png)

## Use an authorized dataset

Required fields: `DOM`, `elevator`, `subway`, `constructionTime`, `floor`, `totalPrice`, `square`, `Lat`, `Lng`. The original coursework used a CSV encoded in GBK; the demo uses UTF-8.

```bash
python analysis.py --input data/housing_data.csv --encoding gbk --output outputs-private
```

The per-square-meter calculation reproduces the course formula (total price ÷ area × 1000). Confirm the price scale for any new dataset; the script does not infer or convert currencies.

## Provenance

Adapted from Neda Esfandiari's Quera College Data Analysis with Python coursework (June 2025), subsequently adapted into an executable portfolio pipeline with demo data, validation and tests. No course dataset, original assignment text or real locations are redistributed. This is an educational portfolio project.

# New_ETL_Pipeline: Ecommerce ETL

A small, VS Code-ready Python ETL project. It extracts the UCI Online Retail transaction data, cleans line items, calculates revenue, and writes curated transaction and sales summary CSVs.

## Source data

Uses the [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail), 541,909 transaction lines from a UK online retailer (2010–2011). The full workbook is downloaded on demand and is intentionally excluded from Git. `data/raw/online_retail_sample.csv` is a tiny representative sample for an immediate smoke run.

## Run in VS Code

1. Open this folder in VS Code.
2. Create and activate a virtual environment: `python -m venv .venv`
3. Install dependencies: `python -m pip install -r requirements.txt`
4. For the included sample: `python -m src.etl --input data/raw/online_retail_sample.csv`
5. To download and process the full source: `python -m src.etl --download`

Outputs are written to `data/processed/`: `clean_transactions.csv` and `sales_by_country.csv`.

## Transformations

- Standardizes column names and types.
- Drops rows missing invoice, stock code, date, quantity, price, or country.
- Excludes cancellations (invoice numbers beginning with `C`), non-positive quantities, and non-positive unit prices.
- Parses invoice timestamps and derives `line_revenue`.
- Aggregates revenue and quantity by country.

The dataset is provided by UCI for research. Check the [UCI dataset page](https://archive.ics.uci.edu/dataset/352/online+retail) for citation and usage details.

## Full-source run

The full UCI workbook was processed successfully: 541,909 source rows produced 530,104 cleaned transaction lines. The generated local outputs are `data/processed/clean_transactions.csv` and `data/processed/sales_by_country.csv`. The full workbook and generated outputs are ignored by Git; rerun `python -m src.etl --download` to recreate them.

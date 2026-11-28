from __future__ import annotations

import argparse
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UCI_XLSX_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
REQUIRED = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]


def download_source(destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading UCI source to {destination} ...")
    with urlopen(UCI_XLSX_URL, timeout=60) as response, destination.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
    return destination


def load_source(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in {".xlsx", ".xls"}:
        frame = pd.read_excel(path, dtype={"InvoiceNo": "string", "StockCode": "string"})
    else:
        frame = pd.read_csv(path, dtype={"InvoiceNo": "string", "StockCode": "string"})
    missing = sorted(set(REQUIRED) - set(frame.columns))
    if missing:
        raise ValueError(f"Source is missing required columns: {', '.join(missing)}")
    return frame


def transform(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame[REQUIRED].copy()
    data["InvoiceNo"] = data["InvoiceNo"].astype("string").str.strip()
    data["StockCode"] = data["StockCode"].astype("string").str.strip()
    data["Description"] = data["Description"].astype("string").str.strip()
    data["Country"] = data["Country"].astype("string").str.strip()
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["CustomerID"] = pd.to_numeric(data["CustomerID"], errors="coerce").astype("Int64")
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce", dayfirst=True)
    data = data.dropna(subset=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "Country"])
    data = data.loc[~data["InvoiceNo"].str.upper().str.startswith("C")]
    data = data.loc[(data["Quantity"] > 0) & (data["UnitPrice"] > 0)].copy()
    data["line_revenue"] = (data["Quantity"] * data["UnitPrice"]).round(2)
    data = data.rename(columns={
        "InvoiceNo": "invoice_no", "StockCode": "stock_code", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "invoice_date", "UnitPrice": "unit_price",
        "CustomerID": "customer_id", "Country": "country",
    })
    return data.sort_values(["invoice_date", "invoice_no", "stock_code"]).reset_index(drop=True)


def run(input_path: Path, output_dir: Path) -> tuple[Path, Path]:
    raw = load_source(input_path)
    clean = transform(raw)
    output_dir.mkdir(parents=True, exist_ok=True)
    transactions_path = output_dir / "clean_transactions.csv"
    summary_path = output_dir / "sales_by_country.csv"
    clean.to_csv(transactions_path, index=False, date_format="%Y-%m-%d %H:%M:%S")
    summary = clean.groupby("country", as_index=False).agg(
        transaction_lines=("invoice_no", "size"),
        invoices=("invoice_no", "nunique"),
        units_sold=("quantity", "sum"),
        revenue=("line_revenue", "sum"),
    ).sort_values("revenue", ascending=False)
    summary["revenue"] = summary["revenue"].round(2)
    summary.to_csv(summary_path, index=False)
    print(f"Read {len(raw):,} rows; wrote {len(clean):,} clean rows to {transactions_path}")
    print(f"Wrote country summary to {summary_path}")
    return transactions_path, summary_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Raw CSV or Excel source path")
    parser.add_argument("--download", action="store_true", help="Download the full UCI workbook before processing")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "processed")
    args = parser.parse_args()
    if args.download:
        source = download_source(ROOT / "data" / "raw" / "OnlineRetail.xlsx")
    elif args.input:
        source = args.input if args.input.is_absolute() else ROOT / args.input
    else:
        parser.error("Provide --input PATH or use --download")
    run(source, args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir)


if __name__ == "__main__":
    main()

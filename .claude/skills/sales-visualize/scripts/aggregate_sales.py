#!/usr/bin/env python3
"""売上CSVを集計してJSONを出力する。標準ライブラリのみで動作し、pandas等は不要。

使い方:
    python3 aggregate_sales.py <CSVファイルまたはCSVを含むディレクトリ> [--top N]
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

# 列名の表記ゆれを吸収する。日本語のCSVを主想定。
COLUMN_ALIASES = {
    "date": ["日付", "年月日", "date"],
    "customer": ["顧客名", "顧客", "取引先", "customer"],
    "product": ["商品名", "商品", "品名", "product"],
    "quantity": ["数量", "qty", "quantity"],
    "unit_price": ["単価", "unit_price", "price"],
    "amount": ["売上金額", "金額", "売上", "amount"],
    "salesperson": ["担当者", "営業担当", "担当", "salesperson"],
}


def find_column(header, candidates):
    for name in candidates:
        if name in header:
            return name
    return None


def to_float(value):
    if value is None:
        return None
    text = str(value).replace(",", "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_month(date_str):
    """'2026-07-01' や '2026/7/1' などから '2026-07' を取り出す。パース不能ならNone。"""
    if not date_str:
        return None
    text = date_str.strip()
    for sep in ("-", "/"):
        parts = text.split(sep)
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].strip().isdigit():
            year = parts[0]
            month = parts[1].strip().zfill(2)
            return f"{year}-{month}"
    return None


def load_rows(paths):
    rows = []
    for path in paths:
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            header = reader.fieldnames or []
            cols = {key: find_column(header, aliases) for key, aliases in COLUMN_ALIASES.items()}
            for raw in reader:
                rows.append((raw, cols))
    return rows


def rank(counter, top):
    items = sorted(counter.items(), key=lambda kv: kv[1], reverse=True)
    return [{"name": name, "amount": round(amount, 2)} for name, amount in items[:top]]


def main():
    parser = argparse.ArgumentParser(description="売上CSVを集計してJSONを出力する")
    parser.add_argument("path", help="CSVファイル、またはCSVを含むディレクトリ")
    parser.add_argument("--top", type=int, default=10, help="ランキングの上位表示件数")
    args = parser.parse_args()

    target = Path(args.path)
    if target.is_dir():
        csv_paths = sorted(target.glob("*.csv"))
    else:
        csv_paths = [target]

    if not csv_paths:
        print(json.dumps({"error": f"CSVが見つかりません: {args.path}"}, ensure_ascii=False))
        sys.exit(1)

    rows = load_rows(csv_paths)

    total_amount = 0.0
    total_quantity = 0.0
    record_count = 0
    skipped_rows = 0
    by_month = defaultdict(float)
    by_product = defaultdict(float)
    by_customer = defaultdict(float)
    by_salesperson = defaultdict(float)
    dates = []

    for raw, cols in rows:
        quantity = to_float(raw.get(cols["quantity"])) if cols["quantity"] else None
        unit_price = to_float(raw.get(cols["unit_price"])) if cols["unit_price"] else None
        amount = to_float(raw.get(cols["amount"])) if cols["amount"] else None
        if amount is None and quantity is not None and unit_price is not None:
            amount = quantity * unit_price
        if amount is None:
            skipped_rows += 1
            continue

        record_count += 1
        total_amount += amount
        if quantity is not None:
            total_quantity += quantity

        date_str = raw.get(cols["date"]) if cols["date"] else None
        if date_str:
            dates.append(date_str.strip())
            month = parse_month(date_str)
            if month:
                by_month[month] += amount

        product = raw.get(cols["product"]) if cols["product"] else None
        if product:
            by_product[product.strip()] += amount

        customer = raw.get(cols["customer"]) if cols["customer"] else None
        if customer:
            by_customer[customer.strip()] += amount

        salesperson = raw.get(cols["salesperson"]) if cols["salesperson"] else None
        if salesperson:
            by_salesperson[salesperson.strip()] += amount

    result = {
        "files": [p.name for p in csv_paths],
        "record_count": record_count,
        "skipped_rows": skipped_rows,
        "total_amount": round(total_amount, 2),
        "total_quantity": round(total_quantity, 2),
        "date_range": {
            "start": min(dates) if dates else None,
            "end": max(dates) if dates else None,
        },
        "monthly_revenue": [
            {"month": month, "amount": round(amount, 2)}
            for month, amount in sorted(by_month.items())
        ],
        "product_ranking": rank(by_product, args.top),
        "customer_ranking": rank(by_customer, args.top),
        "salesperson_ranking": rank(by_salesperson, args.top),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

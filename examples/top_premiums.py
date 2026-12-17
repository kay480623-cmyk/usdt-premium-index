#!/usr/bin/env python3
"""Print the highest USDT premiums from data/latest_snapshot.csv.

Stdlib only. Run from the repo root:  python3 examples/top_premiums.py
"""
import csv
import pathlib

path = pathlib.Path(__file__).resolve().parent.parent / "data" / "latest_snapshot.csv"
rows = list(csv.DictReader(path.open()))
countries = {
    r["currency"]: r["country_or_region"]
    for r in csv.DictReader((path.parent / "countries.csv").open())
}

print(f"Latest snapshot: {rows[0]['date']}  ({len(rows)} currency/source series)\n")
for r in rows[:15]:
    print(
        f"{r['currency']}  {countries.get(r['currency'], '')[:28]:28s} "
        f"premium {float(r['premium_pct']):+8.2f}%   "
        f"USDT mid {r['usdt_mid']:>12s}   official {r['official_usd_rate']:>12s}   "
        f"({r['source']})"
    )

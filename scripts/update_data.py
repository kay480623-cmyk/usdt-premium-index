#!/usr/bin/env python3
"""Refresh data/*.csv from the full 49-currency export on gowha.xyz.

The live JSON API (/api/v1/usdt-p2p) only carries 8 major currencies, so
this script pulls the complete CSV export instead:
  https://gowha.xyz/data/usdt-premium/manifest.json
  https://gowha.xyz/data/usdt-premium/{usdt_premium_daily,
      usdt_premium_hourly,latest_snapshot}.csv
It validates checksums, headers, currency coverage and that row counts /
date range never shrink, then rewrites the auto sections of README.md.
Run daily by .github/workflows/update-data.yml. Stdlib only.
"""
import csv
import hashlib
import io
import json
import pathlib
import re
import statistics
import sys
import time
import urllib.request

BASE = "https://gowha.xyz/data/usdt-premium"
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = {
    "usdt_premium_daily.csv": ["date", "currency", "source", "usdt_buy_median",
        "usdt_sell_median", "usdt_buy_best", "usdt_sell_best", "usdt_mid",
        "spread_pct", "official_usd_rate", "premium_pct", "n_buy_ads",
        "n_sell_ads", "note"],
    "usdt_premium_hourly.csv": ["date", "hour_mmt", "currency", "source",
        "usdt_buy_median", "usdt_sell_median", "usdt_mid",
        "official_usd_rate", "premium_pct"],
    "latest_snapshot.csv": ["date", "currency", "source", "usdt_mid",
        "official_usd_rate", "premium_pct", "spread_pct", "n_buy_ads",
        "n_sell_ads"],
}
# Curated rows for the README snapshot table (SDG excluded: stale official
# rate, see Caveats). Source picked per currency by ads sampled.
TABLE_CURRENCIES = ["YER", "DZD", "LYD", "AOA", "MZN", "SYP", "GNF", "NPR",
                    "TND", "VES", "INR", "NGN", "BDT", "PKR", "PHP", "COP"]


def fetch(url):
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "usdt-premium-index-updater"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry any network error
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"fetch failed {url}: {last}")


def parse_csv(raw, name):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    header = list(rows[0].keys()) if rows else []
    if header != FILES[name]:
        raise SystemExit(f"{name}: unexpected header {header}")
    return rows


def existing_stats(name):
    path = ROOT / "data" / name
    if not path.exists():
        return 0, ""
    rows = list(csv.DictReader(path.open()))
    return len(rows), max((r["date"] for r in rows), default="")


def fmt(v, dp=2):
    return f"{float(v):,.{dp}f}"


def main():
    manifest = json.loads(fetch(f"{BASE}/manifest.json"))
    print(f"manifest: generated {manifest.get('generated_at_utc')}, "
          f"{manifest.get('currency_count')} currencies, "
          f"{manifest.get('date_min')}..{manifest.get('date_max')}")
    if manifest.get("currency_count", 0) < 49:
        raise SystemExit(f"manifest currency_count={manifest.get('currency_count')}")
    parsed = {}
    for name in FILES:
        raw = fetch(f"{BASE}/{name}")
        meta = manifest["files"][name]
        if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
            raise SystemExit(f"{name}: sha256 mismatch vs manifest")
        rows = parse_csv(raw, name)
        if len(rows) != meta["rows"]:
            raise SystemExit(f"{name}: rows {len(rows)} != manifest {meta['rows']}")
        old_rows, old_max = existing_stats(name)
        new_max = max(r["date"] for r in rows)
        if len(rows) < old_rows or new_max < old_max:
            raise SystemExit(
                f"{name}: would shrink ({old_rows}->{len(rows)}, {old_max}->{new_max})")
        currencies = {r["currency"] for r in rows}
        if len(currencies) < 49:
            raise SystemExit(f"{name}: only {len(currencies)} currencies")
        parsed[name] = (raw, rows)
        print(f"{name}: {len(rows)} rows, {len(currencies)} currencies, "
              f"{min(r['date'] for r in rows)}..{new_max}")

    for name, (raw, _) in parsed.items():
        (ROOT / "data" / name).write_bytes(raw)

    daily = parsed["usdt_premium_daily.csv"][1]
    hourly = parsed["usdt_premium_hourly.csv"][1]
    latest = parsed["latest_snapshot.csv"][1]
    snap_date = max(r["date"] for r in latest)
    premiums = [float(r["premium_pct"]) for r in latest if r["premium_pct"]]
    countries = {r["currency"]: r["country_or_region"] for r in
                 csv.DictReader((ROOT / "data" / "countries.csv").open())}

    table = []
    for cur in TABLE_CURRENCIES:
        cands = [r for r in latest if r["currency"] == cur]
        if not cands:
            continue
        r = max(cands, key=lambda x: (int(x["n_buy_ads"] or 0)
                                      + int(x["n_sell_ads"] or 0)))
        table.append(
            f"| {cur} | {countries.get(cur, cur)} | {fmt(r['usdt_mid'], 4).rstrip('0').rstrip('.')} "
            f"| {fmt(r['official_usd_rate'])} | **{float(r['premium_pct']):+.2f}%** "
            f"| {r['source'].capitalize()} |")
    snapshot = "\n".join([
        f"## Latest snapshot ({snap_date})",
        "",
        f"Median premium across all series: **{statistics.median(premiums):+.1f}%**. "
        f"{sum(1 for p in premiums if p > 5)} of {len(latest)} currency/source series "
        f"were above +5%, {sum(1 for p in premiums if p > 10)} above +10%.",
        "",
        "| Currency | Country | USDT mid | Official USD | Premium | Source |",
        "|---|---|---:|---:|---:|---|",
        *table,
        "",
        "Full table: [`data/latest_snapshot.csv`](data/latest_snapshot.csv).",
        "(Sudan/SDG is excluded from this table: its published official rate is stale",
        "by orders of magnitude, so the computed premium measures the official",
        "rate's staleness more than the market. The raw row is kept in the CSV;",
        "see [Caveats](#caveats).)",
    ])
    files_section = "\n".join([
        "| File | Rows | Description |",
        "|---|---:|---|",
        f"| [`data/usdt_premium_daily.csv`](data/usdt_premium_daily.csv) | {len(daily):,} | "
        f"Daily series per currency **and source**, {daily[0]['date']} → {daily[-1]['date']} |",
        f"| [`data/usdt_premium_hourly.csv`](data/usdt_premium_hourly.csv) | {len(hourly):,} | "
        f"Hourly observations, {hourly[0]['date']} → {hourly[-1]['date']} |",
        f"| [`data/latest_snapshot.csv`](data/latest_snapshot.csv) | {len(latest)} | "
        "Most recent day per currency/source, sorted by premium |",
        f"| [`data/countries.csv`](data/countries.csv) | {len(countries)} | "
        "Currency → country/region mapping |",
        "| [`API.md`](API.md) | — | Free live API (no key required) |",
        "| [`examples/top_premiums.py`](examples/top_premiums.py) | — | "
        "Runnable example (Python stdlib only) |",
        "",
        f"**Auto-updated daily** by GitHub Actions from the full 49-currency CSV "
        f"export at [`gowha.xyz/data/usdt-premium/`]({BASE}/manifest.json); "
        "collection runs hourly "
        "and the daily file holds each day's latest observation. For real-time "
        "values use the [free API](API.md). Coverage grows over time — several "
        "currencies (e.g. BRL, MXN, IDR, COP, ZAR, LYD, KZT) were added during "
        "December 2026, so their series start later.",
    ])

    readme_path = ROOT / "README.md"
    readme = readme_path.read_text()
    for marker, body in (("SNAPSHOT", snapshot), ("FILES", files_section)):
        pattern = re.compile(
            rf"(<!-- AUTO:{marker} -->\n).*?(\n<!-- /AUTO:{marker} -->)", re.S)
        if not pattern.search(readme):
            raise SystemExit(f"README missing AUTO:{marker} markers")
        readme = pattern.sub(lambda m: m.group(1) + body + m.group(2), readme)
    readme_path.write_text(readme)
    print(f"README updated: snapshot {snap_date}, median "
          f"{statistics.median(premiums):+.1f}%")


if __name__ == "__main__":
    sys.exit(main())

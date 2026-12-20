# USDT Premium Index — P2P Dollar Premium in 49 Currencies (61 Countries)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Data](https://img.shields.io/badge/data-CSV-blue.svg)](data/)
[![API](https://img.shields.io/badge/API-free%20%2F%20no%20key-green.svg)](API.md)
[![GitHub stars](https://img.shields.io/github/stars/kay480623-cmyk/usdt-premium-index?style=social)](https://github.com/kay480623-cmyk/usdt-premium-index)
[![GitHub last commit](https://img.shields.io/github/last-commit/kay480623-cmyk/usdt-premium-index)](https://github.com/kay480623-cmyk/usdt-premium-index/commits)

**How much more than the official exchange rate do people actually pay for a dollar?**

In much of the world the official USD rate is a fiction: capital controls, import
restrictions and dollar shortages push the real, tradable price far above it.
USDT (Tether) peer-to-peer markets are where that real price shows up first —
quoted in local currency, 24/7, in dozens of countries at once.

This dataset tracks the **USDT P2P premium over the official USD rate** for
**49 currencies covering 61 countries**, collected hourly from Binance P2P and
Bybit P2P since **2026-11-28**, published by [gowha.xyz](https://gowha.xyz/).

```
premium_pct = (USDT P2P mid price in local currency / official USD rate − 1) × 100
```

<!-- AUTO:SNAPSHOT -->
## Latest snapshot (2026-12-20)

Median premium across all series: **+5.5%**. 38 of 69 currency/source series were above +5%, 19 above +10%.

| Currency | Country | USDT mid | Official USD | Premium | Source |
|---|---|---:|---:|---:|---|
| YER | Yemen | 557.2375 | 236.17 | **+135.94%** | Bybit |
| DZD | Algeria | 270.0975 | 139.93 | **+93.02%** | Bybit |
| LYD | Libya | 11.9075 | 6.53 | **+82.23%** | Binance |
| AOA | Angola | 1,036.575 | 926.40 | **+11.89%** | Bybit |
| MZN | Mozambique | 77.4725 | 63.76 | **+21.51%** | Binance |
| SYP | Syria | 150.605 | 134.50 | **+11.97%** | Binance |
| GNF | Guinea | 10,524.4175 | 8,921.74 | **+17.96%** | Binance |
| NPR | Nepal | 163.875 | 148.27 | **+10.53%** | Bybit |
| TND | Tunisia | 3.5575 | 3.11 | **+14.28%** | Bybit |
| VES | Venezuela | 1,096.998 | 947.40 | **+15.79%** | Bybit |
| INR | India | 101.78 | 92.67 | **+9.83%** | Bybit |
| NGN | Nigeria | 1,497.74 | 1,390.52 | **+7.71%** | Bybit |
| BDT | Bangladesh | 132.3725 | 124.61 | **+6.23%** | Bybit |
| PKR | Pakistan | 292.0375 | 276.68 | **+5.55%** | Bybit |
| PHP | Philippines | 64.215 | 64.19 | **+0.04%** | Bybit |
| COP | Colombia | 3,412.0125 | 3,470.08 | **-1.67%** | Binance |

Full table: [`data/latest_snapshot.csv`](data/latest_snapshot.csv).
(Sudan/SDG is excluded from this table: its published official rate is stale
by orders of magnitude, so the computed premium measures the official
rate's staleness more than the market. The raw row is kept in the CSV;
see [Caveats](#caveats).)
<!-- /AUTO:SNAPSHOT -->

## What's in this repo

<!-- AUTO:FILES -->
| File | Rows | Description |
|---|---:|---|
| [`data/usdt_premium_daily.csv`](data/usdt_premium_daily.csv) | 1,389 | Daily series per currency **and source**, 2026-11-28 → 2026-12-20 |
| [`data/usdt_premium_hourly.csv`](data/usdt_premium_hourly.csv) | 32,081 | Hourly observations, 2026-11-28 → 2026-12-20 |
| [`data/latest_snapshot.csv`](data/latest_snapshot.csv) | 69 | Most recent day per currency/source, sorted by premium |
| [`data/countries.csv`](data/countries.csv) | 49 | Currency → country/region mapping |
| [`API.md`](API.md) | — | Free live API (no key required) |
| [`examples/top_premiums.py`](examples/top_premiums.py) | — | Runnable example (Python stdlib only) |

**Auto-updated daily** by GitHub Actions from the full 49-currency CSV export at [`gowha.xyz/data/usdt-premium/`](https://gowha.xyz/data/usdt-premium/manifest.json); collection runs hourly and the daily file holds each day's latest observation. For real-time values use the [free API](API.md). Coverage grows over time — several currencies (e.g. BRL, MXN, IDR, COP, ZAR, LYD, KZT) were added during December 2026, so their series start later.
<!-- /AUTO:FILES -->

### Currencies covered

AFN, AOA, ARS, BDT, BOB, BRL, CDF, CLP, COP, DOP, DZD, EGP, GHS, GNF, GTQ,
HNL, HTG, IDR, INR, IQD, KES, KHR, KZT, LKR, LYD, MAD, MXN, MZN, NGN, NPR,
PEN, PHP, PKR, RUB, SAR, SDG, SYP, TND, TRY, TZS, UAH, UGX, VES, VND, XAF,
XOF, YER, ZAR, ZMW — see [`data/countries.csv`](data/countries.csv).
XAF and XOF are the Central and West African CFA franc zones (14 countries).

## Quick start

### CSV with Python / pandas

```python
import pandas as pd

df = pd.read_csv("data/usdt_premium_daily.csv", parse_dates=["date"])

# Nigeria premium over time (Bybit series)
ngn = df[(df.currency == "NGN")].sort_values("date")
print(ngn[["date", "usdt_mid", "official_usd_rate", "premium_pct"]].tail())

# Highest premiums on the latest day
latest = df[df.date == df.date.max()].sort_values("premium_pct", ascending=False)
print(latest[["currency", "source", "premium_pct"]].head(10))
```

No pandas? Run the stdlib example: `python3 examples/top_premiums.py`

### Live API (free, no key)

```bash
curl -s https://gowha.xyz/api/v1/usdt-p2p
```

Real response captured 2026-12-17 (abridged to 2 of 8 currencies):

```json
{
  "ok": true,
  "data": {
    "updated_at": "2026-12-17 17:10:02",
    "currencies": {
      "INR": {
        "mid": 103.0175,
        "buy_med": 102.555,
        "sell_med": 103.48,
        "official_per_usd": 92.213571,
        "premium_pct": 11.72,
        "source": "binance",
        "updated_at": "2026-12-17 17:10:02"
      },
      "NGN": {
        "mid": 1506.3025,
        "buy_med": 1501.5,
        "sell_med": 1511.105,
        "official_per_usd": 1384.669597,
        "premium_pct": 8.78,
        "source": "bybit",
        "updated_at": "2026-12-17 16:55:01"
      }
    }
  }
}
```

The live endpoint serves the 8 most-traded currencies (BDT, BRL, IDR, INR,
MXN, NGN, PKR, VND); the full 49-currency history is in the CSVs.
Full reference: [`API.md`](API.md).

## Fields

### `usdt_premium_daily.csv`

| Column | Meaning |
|---|---|
| `date` | Calendar date, Asia/Rangoon (UTC+6:30) |
| `currency` | ISO 4217 code of the local fiat currency |
| `source` | P2P venue: `binance`, `bybit` (RUB: `bestchange`) |
| `usdt_buy_median` | Median price (local currency per 1 USDT) of buy-side ads* |
| `usdt_sell_median` | Median price of sell-side ads* |
| `usdt_buy_best` / `usdt_sell_best` | Best quoted ad price on each side |
| `usdt_mid` | Midpoint of the two medians — the headline USDT price |
| `spread_pct` | (buy median − sell median) / mid × 100; can be negative in thin/crossed books |
| `official_usd_rate` | Official/market reference rate, local currency per 1 USD |
| `premium_pct` | (usdt_mid / official_usd_rate − 1) × 100 |
| `n_buy_ads` / `n_sell_ads` | Ads sampled per side (Binance sample capped at 10 per side) |
| `note` | Data-quality note when an official-rate override was applied |

\* Venue convention: on Binance/Bybit P2P, "buy" ads are merchants selling
USDT to you; medians are taken after removing ads more than 3% away from the
side's median (outlier/scam-ad filter).

### `usdt_premium_hourly.csv`

`date`, `hour_mmt` (hour of day, Asia/Rangoon), `currency`, `source`,
`usdt_buy_median`, `usdt_sell_median`, `usdt_mid`, `official_usd_rate`,
`premium_pct`. Bybit is sampled at minute :25 and Binance at minute :40 of
each hour; the daily file holds the day's latest observation per
currency/source.

## Methodology

1. **P2P prices** — hourly snapshots of USDT/fiat ads on Binance P2P and
   Bybit P2P (RUB via BestChange). Per side, ads >3% from the median are
   dropped, then the median of the remainder is taken; `usdt_mid` is the
   average of the buy and sell medians. Both venues are kept as separate
   series — they can disagree, especially in thin markets, and that
   disagreement is itself information.
2. **Official rate** — units of fiat per USD from
   [open.er-api.com](https://open.er-api.com) (ExchangeRate-API), with manual
   overrides where that feed is demonstrably stale (e.g. Syria after the
   2026-01-01 100:1 redenomination; overrides are flagged in `note`).
3. **Premium** — `usdt_mid / official_usd_rate − 1`, in percent. Because
   USDT trades at ≈ $1, this is effectively the parallel-market dollar
   premium as priced by the crypto P2P market.

## Caveats

- **Stale official rates dominate some series.** Where the published official
  rate has not moved in years (Sudan is the extreme case), `premium_pct`
  mostly measures official-rate staleness. The raw `usdt_mid` is still a real
  market price; use it directly for those currencies.
- **Thin markets are noisy.** Currencies with few ads (check `n_buy_ads` /
  `n_sell_ads`) can jump between hours and venues — e.g. AOA differed by
  ~35 points between Binance and Bybit on 2026-12-17. Prefer the venue with
  more ads, or average both.
- **P2P price ≠ cash street price.** Payment-method mix, merchant fees and
  KYC tiers all move P2P quotes. Treat the premium as a high-frequency proxy
  for parallel-market pressure, not a street quote.
- **Short history.** Collection started 2026-11-28; the series lengthens
  every day. Do not annualize from the first weeks.
- Prices are rounded to 6 decimal places in the CSV export; premiums to 2.

## Why this exists / live pages

Country pages with live prices, charts and background on each premium:
[gowha.xyz](https://gowha.xyz/) — e.g.
[USDT premium in India](https://gowha.xyz/usdt-premium-india/),
[USDT to NGN](https://gowha.xyz/usdt-to-ngn/),
[dollar to naira black market rate](https://gowha.xyz/dollar-to-naira-black-market/).
Related free tools: [my-coin-safe](https://gowha.xyz/my-coin-safe/) (USDT
freeze / BTC quantum-risk check) and
[Crypto Legacy](https://gowha.xyz/crypto-legacy/) (crypto inheritance).

## Citation

If you use this dataset in research, journalism or a product, please cite:

```bibtex
@misc{gowha_usdt_premium,
  title  = {USDT Premium Index: P2P Dollar Premium in 49 Currencies},
  author = {{gowha.xyz}},
  year   = {2026},
  url    = {https://gowha.xyz/},
  note   = {Hourly Binance/Bybit P2P medians vs. official USD rates, from 2026-11-28}
}
```

A `CITATION.cff` is included, so GitHub's "Cite this repository" button works
once published.

## License

Data and documentation are licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) —
use it commercially, just credit **gowha.xyz** with a link. See
[`LICENSE`](LICENSE). Underlying P2P quotes originate from Binance/Bybit
public ad books and official rates from ExchangeRate-API; this license covers
our collection, cleaning and premium computation.

## Contributing / requests

Want a currency added, a longer history, or bulk/API access beyond the free
tier? Open an issue. Corrections to official-rate overrides are especially
welcome — bring a central-bank source.

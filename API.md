# gowha.xyz Free API

Free JSON API for USDT P2P premiums and Myanmar market rates.
**No API key, no signup.** All endpoints below were verified live on
2026-12-17.

Base URL: `https://gowha.xyz`

Please cache responses and poll at most once per minute — underlying data
refreshes hourly (P2P) or slower. Attribution with a link to
[gowha.xyz](https://gowha.xyz/) is appreciated (CC BY 4.0).

## Endpoints

### `GET /api/v1/usdt-p2p` — USDT P2P premium, 8 major currencies

Live USDT price vs. official USD rate for BDT, BRL, IDR, INR, MXN, NGN, PKR
and VND. (Full 49-currency history: see the CSV export below and
[`data/`](data/) in this repo, auto-updated daily.)

```bash
curl -s https://gowha.xyz/api/v1/usdt-p2p
```

Real response captured 2026-12-17 (abridged):

```json
{
  "ok": true,
  "data": {
    "updated_at": "2026-12-17 17:10:02",
    "currencies": {
      "BDT": {
        "mid": 133.25,
        "buy_med": 131.95,
        "sell_med": 134.55,
        "official_per_usd": 125.027622,
        "premium_pct": 6.58,
        "source": "binance",
        "updated_at": "2026-12-17 17:10:02"
      },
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
    },
    "disclaimer": "..."
  }
}
```

| Field | Meaning |
|---|---|
| `mid` | USDT mid price, local currency per 1 USDT |
| `buy_med` / `sell_med` | Median buy-side / sell-side P2P ad price |
| `official_per_usd` | Official reference rate, local currency per 1 USD |
| `premium_pct` | `(mid / official_per_usd − 1) × 100` |
| `source` | Venue the quote came from: `binance` or `bybit` |
| `updated_at` | Quote timestamp, Asia/Rangoon (UTC+6:30) |

There are no query parameters; the endpoint always returns all 8 currencies.
Python:

```python
import requests

data = requests.get("https://gowha.xyz/api/v1/usdt-p2p", timeout=15).json()["data"]
for cur, q in sorted(data["currencies"].items()):
    print(cur, f"{q['premium_pct']:+.2f}%", q["source"])
```

### `GET /api/v1/rates` — Myanmar USD/USDT market rates

Market (parallel) USD and USDT prices in MMK vs. the central-bank reference
rate, plus cross rates. Real excerpt, 2026-12-17:

```json
{
  "ok": true,
  "data": {
    "updated_at": "2026-12-17T17:10:02+06:30",
    "usd_mmk": {
      "market_p2p_mid": 5379.25,
      "market_p2p_buy": 5425.5,
      "market_p2p_sell": 5333.0,
      "official_central_bank": 2099.57,
      "premium_vs_official_pct": 156.2,
      "source": "etcurrency"
    },
    "usdt_mmk": {
      "bybit_mid": 5374.5,
      "bybit_bid_best": 5359.0,
      "bybit_ask_best": 5390.0,
      "bybit_spread_pct": 0.58
    }
  }
}
```

### `GET /api/v1/gold` — Yangon gold shop prices

Real Yangon shop buy/sell prices (YGEA), updated twice daily, plus
international spot. Real excerpt, 2026-12-17:

```json
{
  "ok": true,
  "data": {
    "updated_at": "2026-12-17T09:35:03+06:30",
    "xau_usd_per_oz": 3678.350098,
    "gold_mmk": {
      "per_kyattha_16pe": { "buy": 10410000, "sell": 10510000 }
    },
    "source": "YGEA Yangon shop price via SetLive"
  }
}
```

### `GET /api/v1/all` — everything in one call

Combined payload of rates, gold and the other feeds below.

### Other Myanmar market endpoints

| Endpoint | Contents |
|---|---|
| `GET /api/v1/fuel` | Yangon fuel prices (MMK/litre) |
| `GET /api/v1/rice` | Wholesale rice prices, Yangon War Tan market |
| `GET /api/v1/food` | Yangon retail food prices |

### Full 49-currency CSV export (hourly)

The complete dataset behind this repo, regenerated hourly from the
collector — all 49 currencies, daily + hourly history:

| URL | Contents |
|---|---|
| `GET /data/usdt-premium/manifest.json` | Row counts, date range, currency list, SHA-256 per file |
| `GET /data/usdt-premium/usdt_premium_daily.csv` | Daily series per currency/source |
| `GET /data/usdt-premium/usdt_premium_hourly.csv` | Hourly observations |
| `GET /data/usdt-premium/latest_snapshot.csv` | Latest day per currency/source |

```bash
curl -s https://gowha.xyz/data/usdt-premium/manifest.json
curl -sO https://gowha.xyz/data/usdt-premium/usdt_premium_daily.csv
```

This repo's `data/` directory mirrors these files via a daily GitHub
Actions job, so either source works; the CSVs here carry git history.

## Notes

- Response envelope: `{"ok": true, "data": {...}}`.
- Timestamps are Asia/Rangoon (UTC+6:30) unless an offset is shown.
- P2P data refreshes hourly (Bybit at :25, Binance at :40); gold twice daily.
- No SLA on the free tier. For bulk history use the CSV export above or
  the CSVs in this repo; for higher limits, open an issue.

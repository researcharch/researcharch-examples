"""Compare a few companies side by side on valuation, margins and growth, each figure with its date."""
import os
import time

import requests

BASE = "https://api.researcharch.com"
KEY = os.environ["RESEARCHARCH_API_KEY"]  # a REST key from Settings -> Developer access -> API keys


def call(method, path, **kwargs):
    """One API call; returns its data. Waits and tries again when the answer says when (retry_after_s)."""
    for _ in range(3):
        r = requests.request(method, BASE + path, headers={"Authorization": f"Bearer {KEY}"}, timeout=60, **kwargs)
        body = r.json()
        if r.ok:
            return body["data"]
        error = body["error"]
        if "retry_after_s" in error:
            time.sleep(error["retry_after_s"])
            continue
        raise SystemExit(f"{error['code']}: {error['message']} (request {error['request_id']})")
    raise SystemExit("still failing after 3 tries")


data = call("GET", "/v1/compare", params={"symbols": "AAPL,MSFT,NVDA,GOOGL"})

METRICS = [  # (field, label, kind)
    ("pe", "P/E", "x"), ("ev_ebitda", "EV/EBITDA", "x"), ("gross_margin", "Gross margin", "%"),
    ("operating_margin", "Operating margin", "%"), ("revenue_growth_yoy", "Revenue growth", "%"),
    ("debt_to_equity", "Debt/equity", "x"),
]
companies = [c for c in data["companies"] if c["status"] == "filled"]
for c in data["companies"]:
    if c["status"] != "filled":
        print(f"{c['symbol']}: not compared ({c['reason']})")

print(f"{'':<18}" + "".join(f"{c['symbol']:>10}" for c in companies))
for field, label, kind in METRICS:
    cells = []
    for c in companies:
        value = c["metrics"][field]["value"]
        cells.append("n/a" if value is None else f"{float(value):.1f}" + ("%" if kind == "%" else "x"))
    print(f"{label:<18}" + "".join(f"{cell:>10}" for cell in cells))

for c in companies:
    print(f"{c['symbol']}: ratios as of {c['as_of_date']}, trailing twelve months to {c['ttm_period_end']}, price {c['last_price']['value']} ({c['quote_status']})")

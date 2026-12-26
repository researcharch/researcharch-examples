"""Screen US stocks: technology companies with a P/E under 20 and an operating margin over 25%, largest first."""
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


# Every field with its unit and operators (free to read). Check the ones used here before spending a call.
fields = {f["id"]: f for f in call("GET", "/v1/screener/fields")["fields"]}
for name in ("sector", "pe_ratio", "operating_margin", "revenue_growth", "market_cap"):
    if name not in fields:
        raise SystemExit(f"no screener field {name}")

query = {
    "filters": [
        {"field": "sector", "op": "eq", "value": "Technology"},
        {"field": "pe_ratio", "op": "lte", "value": 20},
        {"field": "operating_margin", "op": "gte", "value": 25},  # percent points: 25 means 25%
    ],
    "fields": ["pe_ratio", "operating_margin", "revenue_growth", "market_cap"],
    "sort": {"field": "market_cap", "order": "desc"},
    "limit": 20,
}

rows, offset = [], 0
while True:
    page = call("POST", "/v1/screener/query", json={**query, "offset": offset})
    rows += page["rows"]
    if not page["more"] or len(rows) >= 40:  # two pages are enough here; each page is one charge
        break
    offset += page["limit"]

print(f"{page['total_matches']} matches, data as of {page['snapshot_as_of']} (financials: {page['financials_period']})")
print(f"{'Symbol':<8}{'Name':<34}{'P/E':>7}{'Op. margin':>12}{'Rev. growth':>13}{'Market cap':>16}")
for row in rows:
    v = row["values"]

    def num(field, fmt):
        value = v[field]["value"]
        return "n/a" if value is None else format(float(value), fmt)

    cap = v["market_cap"]["value"]
    cap_text = "n/a" if cap is None else (f"{float(cap) / 1e9:,.1f}B" if float(cap) >= 1e9 else f"{float(cap) / 1e6:,.0f}M")
    print(f"{row['symbol']:<8}{row['name'][:32]:<34}{num('pe_ratio', '.1f'):>7}{num('operating_margin', '.1f') + '%':>12}"
          f"{num('revenue_growth', '.1f') + '%':>13}{cap_text:>16}")

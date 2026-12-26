"""Pull eight quarters of income statements into a pandas table and work out gross and operating margins."""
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


import pandas as pd

symbol = "AAPL"
data = call("GET", f"/v1/companies/{symbol}/financials", params={"statement": "income", "period": "quarter", "limit": 8})

# One column per quarter, one row per line item; values come as decimal text, so convert them.
table = pd.DataFrame({
    p["period_end"]: {line["metric"]: line["value"]["value"] for line in p["lines"]}
    for p in data["periods"]
}).apply(pd.to_numeric, errors="coerce")
table = table[sorted(table.columns)]  # oldest quarter first

margins = pd.DataFrame({
    "revenue ($B)": table.loc["total_revenue"] / 1e9,
    "gross margin %": table.loc["gross_profit"] / table.loc["total_revenue"] * 100,
    "operating margin %": table.loc["operating_income"] / table.loc["total_revenue"] * 100,
}).round(1)

subject = data["subject"]
print(f"{subject['name']} ({subject['symbol']}, CIK {subject['cik']}), quarterly income statement")
print(margins.to_string())
latest = data["periods"][0]
print(f"Latest: quarter ending {latest['period_end']}, {latest['filing_form']} filed {latest['filed_at']}: {latest['filing_url']}")
table.to_csv(f"{symbol}_income_quarterly.csv")

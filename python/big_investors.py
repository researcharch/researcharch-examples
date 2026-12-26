"""List the largest institutional investors in a stock and what they changed last quarter (SEC Form 13F)."""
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


SYMBOL = "AAPL"

data = call("GET", f"/v1/companies/{SYMBOL}/holders", params={"limit": 15})
if data["summary"] is None:
    raise SystemExit(f"no 13F holders on file for {SYMBOL}")


def show(figure, fmt, scale=1):
    """A figure as text; n/a when it is missing."""
    return "n/a" if figure["value"] is None else format(float(figure["value"]) / scale, fmt)


def change(h):
    """What the investor did in the quarter, as a percent of the shares it held before."""
    if h["first_filing"]:
        return "new filer"  # its first 13F ever: often shares moved from a related company, not a purchase
    if h["new_position"]:
        return "new"
    if h["shares"]["value"] is None or h["shares_change"]["value"] is None:
        return "n/a"
    now, moved = float(h["shares"]["value"]), float(h["shares_change"]["value"])
    return f"{moved / (now - moved) * 100:+.1f}%" if now > moved else "n/a"


s = data["summary"]
print(f"{data['subject']['name']} ({SYMBOL}), 13F filings for the quarter ending {data['quarter']}"
      + ("" if data["quarter_complete"] else " (filings still arriving)"))
print(f"{show(s['filers'], ',.0f')} institutions hold {show(s['ownership_pct'], '.1f')}% of the company\n")
print(f"{'Investor':<38}{'Position':<10}{'Shares (M)':>11}{'Value ($B)':>12}{'% of company':>14}{'Change':>11}")
for h in data["holders"]:
    print(f"{h['investor'][:36]:<38}{h['position']:<10}{show(h['shares'], ',.1f', 1e6):>11}{show(h['value'], ',.1f', 1e9):>12}"
          f"{show(h['ownership_pct'], '.2f'):>14}{change(h):>11}")

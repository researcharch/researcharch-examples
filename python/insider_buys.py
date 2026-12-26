"""List the shares company insiders bought in the last year, from their SEC filings, without counting amendments twice."""
import datetime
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


SYMBOLS = ["NKE", "OXY"]
since = (datetime.date.today() - datetime.timedelta(days=365)).isoformat()

for symbol in SYMBOLS:
    trades, offset = [], 0
    while True:
        # Code P is an open-market or private purchase; grants (A) and option exercises (M) are left out.
        page = call("GET", f"/v1/companies/{symbol}/insider-trades", params={"codes": ["P"], "since": since, "offset": offset})
        trades += page["trades"]
        if not page["more"]:
            break
        offset += len(page["trades"])

    # An amended filing (form 4/A) can report a purchase again. Newest filings come first, so keep the amended line
    # and leave out the same purchase in an earlier filing.
    amended, buys = {}, []
    for t in trades:
        key = (t["insider"], t["transaction_date"], t["security"], t["direct_or_indirect"], t["shares"]["value"])
        if key in amended and amended[key] != t["filing_url"]:
            continue
        if (t["form"] or "").endswith("/A"):
            amended[key] = t["filing_url"]
        buys.append(t)

    print(f"\n{page['subject']['name']} ({symbol}): insider purchases filed since {since}: {len(buys)}")
    total = 0
    for t in buys:
        shares, price = t["shares"]["value"], t["price"]["value"]
        cost = None if shares is None or price is None else float(shares) * float(price)
        total += cost or 0
        shares_text = "n/a" if shares is None else f"{float(shares):,.0f}"
        cost_text = "price not reported" if cost is None else f"at {float(price):,.2f} {t['price']['currency']} = {cost:,.0f}"
        print(f"  {t['transaction_date'] or t['filing_date']}  {t['insider']} ({t['role'] or 'role not reported'})")
        print(f"              {shares_text} shares {cost_text}  {t['filing_url'] or ''}")
    print(f"  Total of the purchases with a price: {total:,.0f}")

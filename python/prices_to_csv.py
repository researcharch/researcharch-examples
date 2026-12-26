"""Download a year of daily prices (with a split- and dividend-adjusted close) for a few stocks to CSV files."""
import csv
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


SYMBOLS = ["AAPL", "MSFT", "NVDA"]
end = datetime.date.today()
start = end - datetime.timedelta(days=365)

for symbol in SYMBOLS:
    bars, window_end = [], end
    while True:
        # Up to 250 bars a call, the latest ones in the range; step back until the whole range is in.
        page = call("GET", f"/v1/listings/{symbol}/prices", params={
            "start": start.isoformat(), "end": window_end.isoformat(),
            "interval": "1d", "adjustment": "adjusted_close", "limit": 250,
        })
        bars = page["bars"] + bars
        if not page["more_bars"] or not page["bars"]:
            break
        window_end = datetime.date.fromisoformat(page["bars"][0]["date"]) - datetime.timedelta(days=1)

    with open(f"{symbol}_daily.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "open", "high", "low", "close", "adjusted_close", "volume"])
        for b in bars:
            writer.writerow([b["date"], b["open"], b["high"], b["low"], b["close"], b["adjusted_close"], b["volume"]])
    print(f"{symbol}: {len(bars)} days, {bars[0]['date']} to {bars[-1]['date']}, last close {bars[-1]['close']} {page['trading_currency']}")

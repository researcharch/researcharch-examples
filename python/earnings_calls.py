"""Find what was said about a topic on a company's earnings calls, with the date and the speaker."""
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


SYMBOL, TOPIC = "NVDA", "gross margin"

data = call("GET", f"/v1/companies/{SYMBOL}/transcripts/search", params={"text": TOPIC, "limit": 10})

print(f"{data['subject']['name']}: {data['total']} passages mention \"{TOPIC}\"; the newest {len(data['passages'])}:")
if data["plan_window"]["since"]:
    print(f"(your plan searches calls since {data['plan_window']['since']})")

last_call = None
for p in data["passages"]:
    c = p["call"]
    if c != last_call:
        print(f"\n{c['fiscal_quarter']} fiscal {c['fiscal_year']}, call on {c['call_date']['value']}")
        last_call = c
    # Show the words around the topic. The speaker can be management or an analyst asking a question.
    text = " ".join(p["excerpt"].split())
    at = max(text.lower().find(TOPIC.lower()), 0)
    start, end = max(at - 150, 0), at + 250
    print(f"  {p['speaker'] or 'Speaker not named'}: {'...' if start else ''}{text[start:end]}{'...' if end < len(text) else ''}")

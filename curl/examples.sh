#!/usr/bin/env sh
# ResearchArch REST API from the command line. Put your REST key in RESEARCHARCH_API_KEY first:
#   export RESEARCHARCH_API_KEY=your_key
# Every answer is {"data", "meta", "usage"}; "usage" says what the call cost and what is left.
set -eu
BASE="https://api.researcharch.com"
AUTH="Authorization: Bearer ${RESEARCHARCH_API_KEY}"

# Find a company by name or ticker
curl -s -H "$AUTH" "$BASE/v1/companies?query=nvidia"

# Latest quotes for several symbols
curl -s -H "$AUTH" "$BASE/v1/quotes?symbols=AAPL,MSFT"

# Valuation ratios, each with its date
curl -s -H "$AUTH" "$BASE/v1/companies/AAPL/ratios?group=valuation"

# Screen: dividend yield of 3% or more, largest first
curl -s -H "$AUTH" -H "Content-Type: application/json" -X POST "$BASE/v1/screener/query" \
  -d '{"filters":[{"field":"dividend_yield","op":"gte","value":3}],"fields":["dividend_yield","market_cap"],"limit":5}'

# Credits used and left this month (free)
curl -s -H "$AUTH" "$BASE/v1/usage"

# ResearchArch API examples

Complete, runnable examples for the [ResearchArch](https://www.researcharch.com) stock data API: company search, quotes,
price history, financial statements, ratios, insider trades, earnings calls, institutional investors, a stock screener and
company comparison for US-listed companies, every
figure with its date and source. Use it from your own scripts (REST) or from Claude and other AI apps (MCP).

You need a ResearchArch account with API access: the Premium and Professional plans include it, or choose an [API plan](https://www.researcharch.com/pricing/api).
New here? A free account can start a one-time API trial, no card needed: the **Start trial** button is in
[Settings → Developer access](https://www.researcharch.com/settings/developer-access).

## Setup

1. Make a **REST** key: [Settings → Developer access](https://www.researcharch.com/settings/developer-access) → API keys.
   It is shown once; keep it like a password.
2. Put it in an environment variable (never in the code):

   ```sh
   export RESEARCHARCH_API_KEY=your_key          # macOS / Linux
   $env:RESEARCHARCH_API_KEY="your_key"          # Windows PowerShell
   ```

3. `pip install -r python/requirements.txt`

Each call uses your plan's monthly credits; every answer says what it cost and what is left, and failed calls cost nothing.

## Python examples

| Script | What it does | Guide |
|---|---|---|
| [`python/prices_to_csv.py`](python/prices_to_csv.py) | A year of daily prices (with an adjusted close) for a few stocks, to CSV | [Historical stock prices](https://www.researcharch.com/reference/use-cases/historical-stock-prices-python) |
| [`python/screen.py`](python/screen.py) | Technology stocks with a P/E under 20 and an operating margin over 25% | [Stock screener API](https://www.researcharch.com/reference/use-cases/stock-screener-api) |
| [`python/statements.py`](python/statements.py) | Eight quarters of an income statement in pandas, with margins and the SEC filing | [Financial statements](https://www.researcharch.com/reference/use-cases/financial-statements-api) |
| [`python/compare.py`](python/compare.py) | Four companies side by side on valuation, margins, growth and debt | [Compare stocks](https://www.researcharch.com/reference/use-cases/compare-stocks-api) |
| [`python/insider_buys.py`](python/insider_buys.py) | Shares company insiders bought in the last year (SEC Form 4), without counting amended filings twice | [API reference](https://www.researcharch.com/reference/api) |
| [`python/earnings_calls.py`](python/earnings_calls.py) | What was said about a topic on a company's earnings calls, with the date and speaker | [API reference](https://www.researcharch.com/reference/api) |
| [`python/big_investors.py`](python/big_investors.py) | The largest institutional investors in a stock and what they changed last quarter (SEC Form 13F) | [API reference](https://www.researcharch.com/reference/api) |

Run one with `python python/screen.py`.

## Other ways in

- **curl:** [`curl/examples.sh`](curl/examples.sh)
- **Claude and other MCP apps:** [`mcp/README.md`](mcp/README.md)

## Docs

- [Quickstart](https://www.researcharch.com/reference/quickstart)
- [REST API reference](https://www.researcharch.com/reference/api) and [OpenAPI](https://api.researcharch.com/openapi.json)
- [MCP tools and credit costs](https://www.researcharch.com/reference/mcp)
- [Errors and when to retry](https://www.researcharch.com/reference/errors)
- [API pricing](https://www.researcharch.com/pricing/api) and [API terms](https://www.researcharch.com/terms/api)

The data is for research, not investment advice. Use of the API is subject to the [API Terms of Use](https://www.researcharch.com/terms/api).

## License

The example code is MIT licensed (see [LICENSE](LICENSE)). The data the API returns is not covered by this license; see the API terms.

# Connect an AI app to ResearchArch (MCP)

The MCP server is `https://mcp.researcharch.com/mcp` (Streamable HTTP).

## Claude (claude.ai, desktop and mobile apps)

No key needed: Claude signs in to your ResearchArch account.

1. In Claude: **Settings → Connectors → Add custom connector**. Name it (for example ResearchArch) and use the address above.
2. Choose **Connect**, sign in to ResearchArch if asked, and choose **Allow**.
3. In a new chat, check the connector is on in the **+** or tools menu, then ask:
   *"Using ResearchArch, what is Apple's P/E ratio, and what were its closing prices over the last week?"*

## Claude Code

Make an **MCP** key (Settings → Developer access → API keys), then:

```sh
claude mcp add --transport http researcharch https://mcp.researcharch.com/mcp --header "Authorization: Bearer YOUR_KEY"
```

`/mcp` in Claude Code lists `researcharch` as connected.

## Other MCP apps

Use the address above, Streamable HTTP, and the header `Authorization: Bearer YOUR_KEY` with an MCP key.
Never put the key in the address: a key in a URL is refused.

## Prompts to try

- *Compare Apple, Microsoft and NVIDIA on valuation and margins.*
- *Show NVIDIA's daily closes for the last month and its biggest one-day move.*
- *Find technology companies with a P/E under 20 and an operating margin over 25%.*

Full list of tools and what each costs: https://www.researcharch.com/reference/mcp

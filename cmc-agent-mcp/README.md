# CMC-Agent-MCP

**Zero-dependency Model Context Protocol (MCP) server & analytical intelligence engine for the CoinMarketCap API.**

Built for **Build with CMC: API Hackathon (Round 2)** — Track: **AI Agents and Automation**.

- **Live Interactive Demo (GitHub Pages):** https://foredstudio.github.io/cmc-agent-mcp/
- **Protocol:** JSON-RPC 2.0 MCP (`2024-11-05`) over both **stdio** (Claude Desktop / Cursor / Gemini CLI) and **Streamable HTTP** (`POST /mcp`, `GET /health`).
- **Zero external dependencies:** Pure Python 3.11+ standard library.

## Why an Agent Tool (Beyond a Plain API Call)?
Raw CoinMarketCap endpoints return large JSON payloads that waste LLM context tokens and still require multi-step quantitative reasoning. **CMC-Agent-MCP** sits between the CMC API and any LLM agent to provide:
1. **`cmc_market_anomalies`** — Multi-signal anomaly radar combining 24h turnover ratio (`volume_24h / market_cap`), 24h-vs-7d pace divergence, and regime tags (`HIGH_TURNOVER_SURGE`, `BULLISH_ACCELERATION`, `REVERSAL_BREAKOUT`, `PULLBACK_IN_UPTREND`).
2. **`cmc_portfolio_risk`** — Live valuation + Herfindahl–Hirschman concentration index (`HHI`), stablecoin buffer %, and deterministic drawdown stress testing (`shock_pct`).
3. **`cmc_rwa_screener`** — Screens tokenized Real World Assets (`ONDO`, `PAXG`, `USDC`) combining CMC quotes with issuer metadata and 24h liquidity grades (`DEEP` / `MODERATE` / `THIN`).
4. **`cmc_budget_guard`** — Built-in CMC API credit governor (`daily_limit`, `used_today`, `cache_hit_ratio`) with TTL caching so autonomous agents never burn through API quotas.
5. **`cmc_quote_latest`** & **`cmc_global_metrics`** — Clean, token-efficient normalized quotes and global dominance metrics with seamless fallback to deterministic sandbox data when `CMC_API_KEY` is not set.

## Quickstart

```bash
# 1. Run all 13 unit & HTTP integration tests
python3 -m unittest discover -v -s tests

# 2. Start MCP server over stdio (with live CMC Pro API key or sandbox mode)
export CMC_API_KEY="your-coinmarketcap-api-key"   # optional; sandbox reference mode works without key
PYTHONPATH=src python3 -m cmc_mcp.server

# 3. Or start Streamable HTTP MCP server
PYTHONPATH=src python3 -m cmc_mcp.server --http --port 8799
curl -s http://127.0.0.1:8799/health
```

## MCP Client Configuration (Claude Desktop / Cursor)
```json
{
  "mcpServers": {
    "cmc-agent-mcp": {
      "command": "python3",
      "args": ["-m", "cmc_mcp.server"],
      "env": {
        "PYTHONPATH": "/path/to/cmc-agent-mcp/src",
        "CMC_API_KEY": "your-key-here"
      }
    }
  }
}
```

## License
MIT

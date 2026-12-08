# OLEG x402 Audit Tools (`io.github.foredstudio/oleg-x402-tools`)

Remote Streamable HTTP MCP server (`https://x402.fored.id/mcp`) offering pay-per-call security and infrastructure audits over **x402 v2.1** (Base mainnet USDC, `eip155:8453`).

## Remote Endpoint
- **MCP (Streamable HTTP)**: `https://x402.fored.id/mcp`
- **Health**: `https://x402.fored.id/health`
- **Payment Rail**: x402 v2.1, USDC on Base (`eip155:8453`)

## Available Paid Audit Tools
| Tool | Price (Base USDC) | Description |
|---|---:|---|
| DNS / TLS Security Audit | `$0.05` | Live DNS records (SPF, DMARC, CAA, DNSSEC) and TLS certificate/cipher inspection |
| GitHub Repository Audit | `$0.10` | Automated public GitHub repository security, hygiene, license, and dependency audit |

## MCP Client Configuration
```json
{
  "mcpServers": {
    "oleg-x402-tools": {
      "type": "streamable-http",
      "url": "https://x402.fored.id/mcp"
    }
  }
}
```

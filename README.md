# OLEG x402 Audit Tools (`io.github.foredstudio/oleg-x402-tools`)

Remote Streamable HTTP MCP server (`https://x402.fored.id/mcp`) offering 7 pay-per-call security, AI-readiness, OpenAPI, and infrastructure audits over **x402 v2.3** (Base mainnet USDC, `eip155:8453`).

## Remote Endpoints
- **MCP (Streamable HTTP)**: `https://x402.fored.id/mcp`
- **x402 Discovery**: `https://x402.fored.id/.well-known/x402`
- **OpenAPI 3.1 Spec**: `https://x402.fored.id/openapi.json`
- **Health**: `https://x402.fored.id/health`
- **Payment Rail**: x402 v2.3, USDC on Base (`eip155:8453`)

## Available Paid Audit Tools (v2.3.0)
| Endpoint | Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/dns-tls-audit` | DNS & TLS Security Audit | `$0.05` | Live DNS (A/AAAA/MX/NS/SPF/DMARC/CAA), TLS validity & HTTPS headers audit (0–100 score) |
| `/api/repo-audit` | GitHub Supply-Chain Audit | `$0.10` | Public GitHub repository trust score (0–100): SPDX license, commit freshness, releases, SECURITY.md |
| `/api/x402-probe` | x402 v2 Compliance Probe | `$0.05` | Probes any public URL for HTTP 402, `PAYMENT-REQUIRED` decode, network/asset/payTo & latency |
| `/api/headers-security-audit` | HTTP Security Headers Audit | `$0.05` | Deep HSTS, CSP, X-Frame-Options, COOP/COEP/CORP, Permissions-Policy & Set-Cookie audit (A–F grade) |
| `/api/robots-llms-audit` | AI-Readiness & Robots/LLMs Audit | `$0.05` | Audits `robots.txt`, `sitemap.xml`, `llms.txt`, `ai-plugin.json`, `agent.json` & `.well-known/x402` |
| `/api/ssl-cert-inspect` | X.509/TLS Certificate Inspector | `$0.05` | Detailed certificate & chain inspection: SANs, key info, expiry days, cipher suite, OCSP/CA URIs |
| `/api/openapi-lint` | OpenAPI / Swagger Security Linter | `$0.10` | Validates & security-audits public OpenAPI/Swagger JSON specs, auth schemes & sensitive query params |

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

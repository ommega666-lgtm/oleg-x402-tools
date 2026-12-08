# OLEG x402 Audit Tools (`io.github.foredstudio/oleg-x402-tools`)

Remote Streamable HTTP MCP server (`https://x402.fored.id/mcp`) offering **23 pay-per-call security, verification, and developer audit endpoints** over **x402 v2.6** (Base mainnet USDC, `eip155:8453`), plus free sample preview tools with no API key required.

## Remote Endpoints
- **MCP (Streamable HTTP)**: `https://x402.fored.id/mcp`
- **x402 Discovery**: `https://x402.fored.id/.well-known/x402`
- **OpenAPI 3.1 Spec**: `https://x402.fored.id/openapi.json`
- **LLMs Summary**: `https://x402.fored.id/llms.txt`
- **Health**: `https://x402.fored.id/health`
- **Payment Rail**: x402 v2.6, USDC on Base (`eip155:8453`)

## Available Paid Audit Tools (v2.6)
| Endpoint | Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/dns-tls-audit` | DNS & TLS Security Audit | `$0.05` | Single-call DNS (A/AAAA/MX/NS/SPF/DMARC/CAA), TLS certificate validity, and HTTPS security header audit with 0-100 score and ALLOW/WARN/RISK verdict. |
| `/api/repo-audit` | GitHub Supply-Chain & Maintenance Audit | `$0.10` | Single-call GitHub repository trust score (0-100): license SPDX, commit freshness, releases, archived/fork flags, and SECURITY.md check. |
| `/api/x402-probe` | x402 v2 Endpoint Compliance Probe | `$0.05` | Probes any public URL for x402 v2 compliance (HTTP 402, PAYMENT-REQUIRED header decode, network/asset/amount/payTo extraction, and latency). |
| `/api/headers-security-audit` | HTTP Security Headers Audit | `$0.05` | Deep HTTP security headers & cookie flags audit (HSTS, CSP, X-Frame-Options, COOP/COEP/CORP, Permissions-Policy, Referrer-Policy, Set-Cookie) with 0-100 score and A-F grade. |
| `/api/robots-llms-audit` | AI-Readiness & Robots/LLMs Audit | `$0.05` | Audits domain AI-readiness & SEO indexing: robots.txt, sitemap.xml, llms.txt, /.well-known/ai-plugin.json, agent.json, and /.well-known/x402. |
| `/api/ssl-cert-inspect` | X.509/TLS Certificate Inspector | `$0.05` | Detailed X.509/TLS certificate & chain inspection: SANs, key info, expiry days, cipher suite, TLS protocol, OCSP/CA issuer URIs, and trust verdict. |
| `/api/openapi-lint` | OpenAPI / Swagger Security Linter | `$0.10` | Validates & security-audits any public OpenAPI/Swagger JSON spec: version, servers, auth schemes, path/response coverage, and sensitive query param warnings. |
| `/api/rdap-domain-audit` | RDAP Domain Trust Audit | `$0.05` | RDAP domain registration & trust audit: domain age, registrar, expiration, DNSSEC delegation status, nameservers, and EPP lock flags. |
| `/api/email-auth-audit` | Email Anti-Spoofing Auth Audit | `$0.05` | Deep email authentication audit: SPF qualifiers, DMARC policy (reject/quarantine/none), MX, MTA-STS policy, TLS-RPT, and BIMI with 0-100 anti-spoofing score. |
| `/api/npm-pkg-audit` | npm Package Supply-Chain Audit | `$0.05` | Public npm registry supply-chain audit: package age, maintainers, deprecation status, license, repository, TypeScript types, and 0-100 trust score. |
| `/api/pypi-pkg-audit` | PyPI Package Supply-Chain Audit | `$0.05` | Public PyPI package supply-chain audit: release count & freshness, license, Python version support, project_urls, yanked status, and 0-100 trust score. |
| `/api/github-repo-health` | GitHub Repository Health & Bus-Factor Audit | `$0.10` | Deep GitHub community profile, contributor bus-factor concentration, language mix, and engineering health audit with 0-100 score and HEALTHY/MODERATE/AT_RISK verdict. |
| `/api/seo-meta-audit` | SEO & Social Metadata Audit | `$0.05` | Audits public HTML pages for SEO & social readiness: title, meta description, canonical, robots, viewport, H1, Open Graph, Twitter Card, and JSON-LD structured data. |
| `/api/webhook-security-audit` | Webhook Receiver Security Audit | `$0.05` | Safely probes public HTTPS webhook receivers: verifies TLS trust, unsigned POST rejection (401/403/400), redirect handling, HSTS, and rate-limit headers. |
| `/api/json-schema-audit` | JSON Schema Security & Quality Linter | `$0.05` | Audits public JSON Schema documents: $schema dialect, depth/complexity, property description coverage, additionalProperties strictness, and ReDoS regex pattern hints. |
| `/api/sitemap-robots-crawl` | Sitemap & Robots.txt Crawl Analyzer | `$0.05` | Deep robots.txt and XML sitemap crawl analyzer: Disallow/Allow rules, crawl-delay, urlset/sitemapindex detection, lastmod coverage, and insecure http:// URL checks. |
| `/api/jwt-security-audit` | JWT Security & Claims Auditor | `$0.05` | Audits JWT header & claims for security flaws: alg=none, weak HS* without kid, missing exp, excessive TTL, jku/x5u remote key injection, and unencrypted PII keys. |
| `/api/cron-explain` | Cron Expression Explainer & UTC Schedule Predictor | `$0.02` | Validates 5-field cron expressions and @shortcuts, returns plain-English explanation, frequency class, next 5 UTC execution timestamps, and POSIX gotcha warnings. |
| `/api/cors-preflight-audit` | CORS Preflight & Origin-Reflection Security Audit | `$0.05` | Probes public HTTPS endpoints with OPTIONS preflight & GET Origin headers to detect arbitrary origin reflection, wildcard+credentials misconfigs, null origin, and missing Vary: Origin. |
| `/api/security-txt-audit` | RFC 9116 security.txt Compliance Audit | `$0.05` | Audits domain vulnerability disclosure readiness via /.well-known/security.txt: checks Contact, Expires validity, Canonical, Encryption, Policy, and PGP clearsignature. |
| `/api/csp-policy-audit` | Content-Security-Policy (CSP) XSS Bypass Auditor | `$0.05` | Deep directive-by-directive CSP analyzer for any public HTTPS URL or raw policy string: detects unsafe-inline/eval, wildcard/data:, CDN JSONP bypass hosts, missing base-uri and frame-ancestors. |
| `/api/github-release` | GitHub latest release | `$0.001` | Latest public GitHub repository release: tag, publish time, URL and downloadable assets. Query owner and repo. |
| `/api/digest` | Public data digest | `$0.001` | Machine-paid deterministic public-data digest |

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

## Technical Guide & 24h Manual Express Audit
- **Walkthrough (`curl` + MCP setup)**: [Shipping 16 Pay-Per-Call Security Audit APIs Over HTTP 402 (Base USDC) and Remote MCP (dev.to)](https://dev.to/0000fored/shipping-16-pay-per-call-security-audit-apis-over-http-402-base-usdc-and-remote-mcp-3i32)
- **24h Manual Engineering / API / Security Audit**: [https://fored.id/audit](https://fored.id/audit) (`1,500 UAH / $33` fixed price)

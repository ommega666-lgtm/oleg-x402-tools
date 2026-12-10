# OLEG x402 Audit Tools (`io.github.foredstudio/oleg-x402-tools`)

[![foredstudio/oleg-x402-tools MCP server](https://glama.ai/mcp/servers/foredstudio/oleg-x402-tools/badges/score.svg)](https://glama.ai/mcp/servers/foredstudio/oleg-x402-tools)

Remote Streamable HTTP MCP server (`https://x402.fored.id/mcp`) offering **366 pay-per-call** Web3, Smart-Contract, DeFi, DevSecOps, IaC/Kubernetes/Terraform, DNS/TLS/DMARC, MCP/A2A/OpenAPI, and developer verification endpoints plus **727 MCP tools** (paid + free `sample_*` previews) over **x402 v2.59** (Base Mainnet `eip155:8453` + Polygon `eip155:137` USDC, `$0.001–$0.10`/call, no API key required; **93+ verified paid calls / $4.047 USDC**; **x402-list.com ownership verified** for 366 routes; **Coinbase CDP v2 facilitator ready** with automatic PayAI fallback).

Prefer a browser UI or fiat checkout? Run a **free 10-second live security/TLS/SEO scan** and unlock an instant 17-point automated report (**299 UAH / ~$6.60 via Monobank Acquiring, <60s webhook auto-fulfillment**) at **[https://fored.id/audit](https://fored.id/audit)**.

## Remote Endpoints & AI Discovery
- **Web Audit Funnel (Monobank UAH / Apple Pay / Google Pay)**: `https://fored.id/audit` (free 10s scan: `POST https://fored.id/api/mini-audit`)
- **Root LLM Index**: `https://fored.id/llms.txt`
- **MCP (Streamable HTTP)**: `https://x402.fored.id/mcp` (727 tools, protocol `2025-03-26`, `featuredTop15PaidEndpoints`)
- **x402 Discovery**: `https://x402.fored.id/.well-known/x402` & `https://x402.fored.id/.well-known/x402.json`
- **A2A Agent Card**: `https://x402.fored.id/.well-known/agent.json`
- **OpenAPI 3.1 Spec**: `https://x402.fored.id/openapi.json`
- **x402 LLM Index**: `https://x402.fored.id/llms.txt`
- **Live Conversion Stats**: `https://x402.fored.id/api/stats/conversion`
- **Health**: `https://x402.fored.id/health`
- **Payment Rail**: x402 v2, exact USDC on Base (`eip155:8453`) & Polygon (`eip155:137`), payee `0x3E8e8bf8F83bb88be3529293f6c76F0F10Eab6a9`, facilitators: Coinbase CDP v2 (`https://api.cdp.coinbase.com/platform/v2/x402`, env-gated ES256/Ed25519 JWT) + PayAI (`https://facilitator.payai.network`)
- **Directory Verification**: `x402-list.com` ownership **verified** (366 routes), `x402-trust.com` verified badge, `settled.tools` 79/79, `x402scan` 126+, Official MCP Registry `v2.59.0`, MCPize active
- [Radar Cripto Omega x402 Suite](https://tryponcho.com/m/x402.omegascriptsvip.com) ([GitHub](https://github.com/ommega666-lgtm/omega-x402-suite) | [x402scan](https://www.x402scan.com/recipient/0x1f4EE77D40AF1bb7b2B88AEBB34dE41048623E59/resources)) — 8 live x402 v2 pay-per-call endpoints on Base Mainnet (USDC): anti-rug token scanner, domain phishing audit, Base wallet check, headless Chromium Markdown scraper, code security scanner, OCR, and GPU Whisper transcription (`$0.02`–`$0.25` USDC).

## Quickstart (`x402-fetch` & `curl`)

```js
import { wrapFetchWithPayment } from 'x402-fetch';
const fetchWithPayment = wrapFetchWithPayment(fetch, walletClient);

// Auto-pay $0.05 Base USDC for x402 v2 compliance probe
const res = await fetchWithPayment(
  'https://x402.fored.id/api/x402-probe?url=https%3A%2F%2Fx402.fored.id%2Fapi%2Fdns-tls-audit'
);
console.log(await res.json());
```

```bash
# Inspect HTTP 402 PAYMENT-REQUIRED header (zero cost)
curl -i -sS "https://x402.fored.id/api/github-release?owner=coinbase&repo=x402"
```

## TOP 15 Proven-Paying Endpoints (Base & Polygon USDC)

Every endpoint below is pinned at the top of `/.well-known/x402`, `/llms.txt`, `/mcp`, and `/` and returns a standard **HTTP 402 `PAYMENT-REQUIRED`** header on `GET`/`POST`/`HEAD` (and RFC `405` with `Allow: GET, POST, HEAD, OPTIONS` on unsupported methods) with zero API keys or signup required.

| # | Endpoint | Paid | Price (USDC) | MCP Tool | Copy-Paste `curl` (Inspect 402 Challenge) |
| --- | --- | --- | --- | --- | --- |
| 1 | `GET /` | 5 | `$0.001` | `digest` | `curl -i -sS "https://x402.fored.id/"` |
| 2 | `GET /api/x402-probe` | 5 | `$0.05` | `x402_probe` | `curl -i -sS "https://x402.fored.id/api/x402-probe?url=https%3A%2F%2Fx402.fored.id%2Fapi%2Fdns-tls-audit"` |
| 3 | `GET /api/github-release` | 2 | `$0.02` | `github_release` | `curl -i -sS "https://x402.fored.id/api/github-release?owner=coinbase&repo=x402"` |
| 4 | `GET /api/github-repo-health` | 2 | `$0.10` | `github_repo_health` | `curl -i -sS "https://x402.fored.id/api/github-repo-health?owner=coinbase&repo=x402"` |
| 5 | `GET /api/json-schema-audit` | 2 | `$0.05` | `json_schema_audit` | `curl -i -sS "https://x402.fored.id/api/json-schema-audit?url=https%3A%2F%2Fx402.fored.id%2Fopenapi.json"` |
| 6 | `GET /api/seo-meta-audit` | 2 | `$0.05` | `seo_meta_audit` | `curl -i -sS "https://x402.fored.id/api/seo-meta-audit?url=https%3A%2F%2Fgithub.com"` |
| 7 | `GET /api/sitemap-robots-crawl` | 2 | `$0.05` | `sitemap_robots_crawl` | `curl -i -sS "https://x402.fored.id/api/sitemap-robots-crawl?domain=cloudflare.com"` |
| 8 | `GET /api/webhook-security-audit` | 2 | `$0.05` | `webhook_security_audit` | `curl -i -sS "https://x402.fored.id/api/webhook-security-audit?url=https%3A%2F%2Fx402.fored.id%2Fhealth"` |
| 9 | `GET /api/a2a-agent-card-audit` | 1 | `$0.05` | `a2a_agent_card_audit` | `curl -i -sS "https://x402.fored.id/api/a2a-agent-card-audit?url=https%3A%2F%2Fx402.fored.id%2F.well-known%2Fagent-card.json"` |
| 10 | `GET /api/apache-htaccess-audit` | 1 | `$0.05` | `apache_htaccess_audit` | `curl -i -sS "https://x402.fored.id/api/apache-htaccess-audit?conf=Options+-Indexes"` |
| 11 | `GET /api/base-usdc-calldata-builder` | 1 | `$0.03` | `base_usdc_calldata_builder` | `curl -i -sS "https://x402.fored.id/api/base-usdc-calldata-builder?to=0x3E8e8bf8F83bb88be3529293f6c76F0F10Eab6a9&amountUsdc=1"` |
| 12 | `GET /api/base-wallet-portfolio-audit` | 1 | `$0.05` | `base_wallet_portfolio_audit` | `curl -i -sS "https://x402.fored.id/api/base-wallet-portfolio-audit?address=0x3E8e8bf8F83bb88be3529293f6c76F0F10Eab6a9"` |
| 13 | `GET /api/base64-hex-hash-toolkit` | 1 | `$0.02` | `base64_hex_hash_toolkit` | `curl -i -sS "https://x402.fored.id/api/base64-hex-hash-toolkit?text=oleg-x402&mode=encode"` |
| 14 | `GET /api/caddyfile-config-audit` | 1 | `$0.05` | `caddyfile_config_audit` | `curl -i -sS "https://x402.fored.id/api/caddyfile-config-audit?caddyfile=example.com+%7B+reverse_proxy+127.0.0.1%3A8787+%7D"` |
| 15 | `GET /api/cidr-subnet-calculator` | 1 | `$0.02` | `cidr_subnet_calculator` | `curl -i -sS "https://x402.fored.id/api/cidr-subnet-calculator?cidr=10.42.8.0%2F22"` |

### Remote MCP Config (Claude Desktop / Cursor / Codex / Gemini CLI)

```json
{
  "mcpServers": {
    "oleg-x402-tools": {
      "type": "http",
      "url": "https://x402.fored.id/mcp"
    }
  }
}
```

### LangChain / CrewAI / Python Agent Integration

```python
# LangChain MCP Adapters (Streamable HTTP — 727 tools, zero API key)
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "oleg-x402-tools": {"transport": "streamable_http", "url": "https://x402.fored.id/mcp"}
})
tools = await client.get_tools()

# CrewAI MCPServerAdapter
# from crewai_tools import MCPServerAdapter
# with MCPServerAdapter({"url": "https://x402.fored.id/mcp", "transport": "streamable-http"}) as tools: ...
```

## Working `curl` Quickstart (Zero API Key)

```bash
# 1. Free 10-second live TLS, security headers & SEO scan (fored.id/audit)
curl -sS -X POST https://fored.id/api/mini-audit \
  -H "Content-Type: application/json" \
  -d '{"url":"https://fored.id"}' | jq '{score, grade, checks_passed, checks_total, tls}'

# 2. Free live sample schemas on x402.fored.id (no payment required)
curl -sS "https://x402.fored.id/api/sample/dns-tls-audit?domain=example.com" | jq .
curl -sS "https://x402.fored.id/api/sample/headers-security-audit?url=https://example.com" | jq .
curl -sS "https://x402.fored.id/api/sample/geo-ai-readiness-audit?domain=x402.fored.id" | jq .

# 3. Inspect live HTTP 402 PAYMENT-REQUIRED challenge (Base Mainnet USDC)
curl -i -sS "https://x402.fored.id/api/dns-tls-audit?domain=example.com" | head -n 20
```

## New in v2.52.0 (Squid Proxy, Varnish VCL, Postfix SMTP Relay & BIND9 DNS Security Audits)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/squid-proxy-security-audit` | `squid_proxy_security_audit` | `$0.01` | Deterministic Squid `squid.conf` security auditor (`http_access allow all`, missing `deny all`, `Safe_ports`/`SSL_ports` CONNECT restrictions, `cachemgr_passwd none`, `forwarded_for`/`via` leaks) |
| `/api/varnish-vcl-security-audit` | `varnish_vcl_security_audit` | `$0.01` | Deterministic Varnish VCL security auditor (unauthenticated `PURGE`/`BAN` without ACL, `X-Forwarded-Host` cache poisoning, unsafe `Set-Cookie`/`Authorization` stripping, `X-Varnish`/`Via` exposure) |
| `/api/postfix-maincf-security-audit` | `postfix_maincf_security_audit` | `$0.01` | Deterministic Postfix `main.cf` SMTP relay & TLS auditor (`0.0.0.0/0` open relay, missing `reject_unauth_destination`, cleartext TLS, legacy SSLv2/3/TLSv1, SASL without STARTTLS, VRFY enumeration) |
| `/api/bind9-named-security-audit` | `bind9_named_security_audit` | `$0.01` | Deterministic BIND9 `named.conf` DNS security auditor (`allow-transfer { any; }`, open recursion, `allow-update { any; }`, `dnssec-validation no`, version disclosure, missing RRL `rate-limit`) |

## New in v2.51.0 (Vault HCL Policy, WireGuard VPN, Consul ACL & CoreDNS Corefile Security)

| Endpoint | MCP Tool | Price | Description |
| --- | --- | --- | --- |
| `/api/vault-policy-security-audit` | `vault_policy_security_audit` | `$0.01` | Deterministic HashiCorp Vault HCL policy auditor (wildcard `path "*"`, `sudo` capability, `sys/*` & `auth/*`/`identity/*` escalation, broad `secret/data/*` writes, missing parameter constraints & wrapping TTL) |
| `/api/wireguard-config-security-audit` | `wireguard_config_security_audit` | `$0.01` | Deterministic WireGuard VPN config auditor (hardcoded raw Base64 `PrivateKey`, remote `curl\|sh` hooks, unrestricted `0.0.0.0/0` without firewall kill-switch, missing `PresharedKey` PQC, `PostDown`, `PersistentKeepalive`) |
| `/api/consul-acl-security-audit` | `consul_acl_security_audit` | `$0.01` | Deterministic HashiCorp Consul ACL & mesh auditor (`acl.enabled = false`, `default_policy = "allow"`, `acl`/`operator` write, wildcard `service_prefix`/`key_prefix` write, missing mutual TLS verify & gossip encryption) |
| `/api/coredns-corefile-security-audit` | `coredns_corefile_security_audit` | `$0.01` | Deterministic CoreDNS Corefile DNS security auditor (unrestricted AXFR `transfer to *`, open recursive forwarders without `acl`, cleartext upstream vs DoT `tls://`, `0.0.0.0` Prometheus, `debug`, missing `loop`/`bufsize`) |

## New in v2.50.0 (Traefik Security, ArgoCD GitOps, Istio mTLS/AuthZ & Ansible Playbook Hardening)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/traefik-config-security-audit` | `traefik_config_security_audit` | `$0.01` | Deterministic Traefik v2/v3 YAML security & TLS auditor (`api.insecure`, `insecureSkipVerify`, Docker `exposedByDefault`, legacy TLS, HTTPS redirects, security headers, `rateLimit`) |
| `/api/argocd-application-security-audit` | `argocd_application_security_audit` | `$0.01` | Deterministic ArgoCD Application & AppProject GitOps security auditor (wildcard `clusterResourceWhitelist`/`sourceRepos`/`destinations`, `http://` repos, unpinned `HEAD`/`main`, `selfHeal`/`prune`) |
| `/api/istio-security-policy-audit` | `istio_security_policy_audit` | `$0.01` | Deterministic Istio PeerAuthentication & AuthorizationPolicy security auditor (`DISABLE`/`PERMISSIVE` mTLS, empty allow-all rules, wildcard SPIFFE principals/methods/paths, `v1beta1`) |
| `/api/ansible-playbook-security-audit` | `ansible_playbook_security_audit` | `$0.01` | Deterministic Ansible Playbook YAML security & CIS auditor (hardcoded secrets, `validate_certs: false`, `curl\|sh`, `0777` modes, `state: latest`, `ignore_errors`, missing `no_log`) |

## New in v2.49.0 (GitHub Actions Security, TLS Cipher Suites, OpenSSH Hardening & Envoy Proxy Security)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/github-actions-workflow-security-audit` | `github_actions_workflow_security_audit` | `$0.01` | Deterministic GitHub Actions YAML security auditor (`pull_request_target` pwn-request checkouts, `permissions: write-all`, script injection, secret echoes, unpinned action refs, `persist-credentials`) |
| `/api/tls-cipher-suite-audit` | `tls_cipher_suite_audit` | `$0.01` | Deterministic TLS protocol & cipher suite auditor (deprecated SSLv2/SSLv3/TLSv1.0/1.1, broken RC4/3DES/EXPORT/NULL/MD5, non-PFS RSA, CBC padding-oracle suites, TLS 1.3 AEAD readiness) |
| `/api/ssh-config-hardening-audit` | `ssh_config_hardening_audit` | `$0.01` | Deterministic OpenSSH `sshd_config` CIS Benchmark auditor (`Protocol 1`, `PermitRootLogin`, `PasswordAuthentication`, `PermitEmptyPasswords`, X11/Agent forwarding, `MaxAuthTries`, weak SHA-1/CBC crypto) |
| `/api/envoy-proxy-security-audit` | `envoy_proxy_security_audit` | `$0.01` | Deterministic Envoy Proxy YAML security auditor (public `0.0.0.0` admin interface, missing `DownstreamTlsContext`, legacy TLS, `use_remote_address: false` XFF spoofing, path normalization, wildcard CORS, rate limits) |

## New in v2.48.0 (Nginx Security Config, Dockerfile CIS Benchmark, Terraform IAM Least-Privilege & Kubernetes RBAC Escalation)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/nginx-security-config-audit` | `nginx_security_config_audit` | `$0.01` | Deterministic Nginx security & TLS auditor (legacy SSLv2/3/TLSv1/1.1, `proxy_ssl_verify off`, `autoindex on`, cleartext port 80, `server_tokens`, HSTS/nosniff/frame headers, `limit_req`) |
| `/api/dockerfile-cis-benchmark-audit` | `dockerfile_cis_benchmark_audit` | `$0.01` | Deterministic Dockerfile CIS Benchmark & supply-chain auditor (`:latest`/unpinned base, root `USER`, remote `ADD`, `curl|bash`, hardcoded `ENV/ARG` secrets, `EXPOSE 22`, `HEALTHCHECK`) |
| `/api/terraform-iam-least-privilege-audit` | `terraform_iam_least_privilege_audit` | `$0.01` | Deterministic Terraform AWS IAM least-privilege auditor (wildcard `*`/`iam:*` actions, `AdministratorAccess`, `Resource "*"`, `iam:PassRole` escalation, public principals, unconditioned `sts:AssumeRole`) |
| `/api/kubernetes-rbac-escalation-audit` | `kubernetes_rbac_escalation_audit` | `$0.01` | Deterministic Kubernetes RBAC privilege-escalation auditor (`cluster-admin` bindings, wildcard `*` rules, `escalate/bind/impersonate` verbs, `system:unauthenticated`, `secrets` read, `pods/exec`) |

## New in v2.47.0 (Nginx TLS Hardening, Systemd Sandboxing, SQL Zero-Downtime Migrations & OAuth 2.0/PKCE Security)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/nginx-hardening-audit` | `nginx_hardening_audit` | `$0.01` | Deterministic Nginx security & TLS auditor (legacy TLSv1/1.1, off-by-slash alias traversal, `autoindex`, `server_tokens`, HSTS/nosniff/clickjacking headers) |
| `/api/systemd-unit-hardening-audit` | `systemd_unit_hardening_audit` | `$0.01` | Deterministic Linux systemd `.service` unit sandboxing auditor (root user, `NoNewPrivileges`, `ProtectSystem=strict`, `ProtectHome`, `PrivateTmp`, `CAP_SYS_ADMIN`, cgroup limits) |
| `/api/sql-migration-safety-audit` | `sql_migration_safety_audit` | `$0.01` | Deterministic SQL schema migration zero-downtime auditor (`lock_timeout`, non-concurrent `CREATE INDEX`, `DROP`/`TRUNCATE`, `NOT NULL` without `DEFAULT`, `ALTER COLUMN TYPE`, unbounded `DELETE`/`UPDATE`) |
| `/api/oauth2-pkce-config-audit` | `oauth2_pkce_config_audit` | `$0.01` | Deterministic OAuth 2.0/2.1 & OIDC PKCE config auditor (deprecated implicit/password grants, missing/`plain` PKCE, wildcard/HTTP `redirect_uris`, CSRF `state`, access token TTL) |

## New in v2.45.0 (Dockerfile CIS, CSP Header XSS, Solidity ERC-20/EIP-2612 Permit & GraphQL SDL Security)
| Endpoint | MCP Tool | Price (Base+Polygon USDC) | Description |
|---|---|---:|---|
| `/api/dockerfile-cis-audit` | `dockerfile_cis_audit` | `$0.01` | Deterministic Dockerfile CIS Benchmark auditor (root user, unpinned `:latest`, hardcoded ENV/ARG secrets, `curl|sh`, exposed ports) |
| `/api/csp-header-security-audit` | `csp_header_security_audit` | `$0.01` | Deterministic Content-Security-Policy (CSP) XSS & clickjacking auditor (`unsafe-inline`, wildcards, `object-src`, `frame-ancestors`) |
| `/api/sol-erc20-permit-audit` | `sol_erc20_permit_audit` | `$0.01` | Deterministic Solidity ERC-20 & EIP-2612 `permit()` static auditor (deadline/nonce replay, `ecrecover` zero-addr/malleability, CEI reentrancy, unrestricted mint) |
| `/api/graphql-schema-security-audit` | `graphql_schema_security_audit` | `$0.01` | Deterministic GraphQL SDL security auditor (cyclic DoS graphs, unbounded lists, exposed secret fields, unguarded admin/delete mutations) |

## New in v2.28.0 (DNS Email Auth, Robots/Sitemap AI, x402 Header, ABI Collisions, JSON Schema ReDoS, JWKS, SEO/JSON-LD, ERC-20 Honeypot, MCP Prompt-Injection & Webhook HMAC)
| Endpoint | MCP Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/dns-spf-dmarc-dkim-policy-auditor` | `dns_spf_dmarc_dkim_policy_auditor` | `$0.02` | Deterministic DNS SPF (RFC 7208 10-lookup limit, `+all`), DMARC (`p=none`, `pct`, `rua`), and DKIM RSA key strength auditor |
| `/api/robots-sitemap-ai-crawler-auditor` | `robots_sitemap_ai_crawler_auditor` | `$0.01` | Deterministic `robots.txt` and XML sitemap auditor for AI bot policies (`GPTBot`, `ClaudeBot`, `PerplexityBot`), `crawl-delay`, and `http://` URLs |
| `/api/x402-payment-header-verifier` | `x402_payment_header_verifier` | `$0.01` | Deterministic x402 `PAYMENT-REQUIRED` base64/JSON decoder and compliance validator (v2 schema, CAIP-2, Base USDC, `payTo`, TTL) |
| `/api/solidity-abi-selector-collision-auditor` | `solidity_abi_selector_collision_auditor` | `$0.02` | Deterministic Solidity ABI JSON auditor for duplicate signatures, privileged admin/upgrade functions, `selfdestruct`, and payable fallbacks |
| `/api/json-schema-redos-and-strictness-auditor` | `json_schema_redos_and_strictness_auditor` | `$0.01` | Deterministic JSON Schema linter for catastrophic backtracking ReDoS regexes, missing `additionalProperties: false`, and unbounded strings/arrays |
| `/api/jwt-jwk-jwks-security-auditor` | `jwt_jwk_jwks_security_auditor` | `$0.02` | Deterministic JWT and JWKS JSON security auditor for `alg=none`, leaked private key fields (`d`/`p`/`q`), `jku`/`x5u` SSRF, and weak RSA keys |
| `/api/seo-opengraph-jsonld-grader` | `seo_opengraph_jsonld_grader` | `$0.01` | Deterministic HTML SEO, Open Graph, and JSON-LD structured data grader (title/description, canonical, viewport, H1, OG, JSON-LD) |
| `/api/smart-contract-erc20-fee-and-honeypot-linter` | `smart_contract_erc20_fee_and_honeypot_linter` | `$0.02` | Deterministic Solidity ERC-20 token honeypot linter detecting blacklist/freeze traps, mutable sell/buy fees, unrestricted `mint()`, and `delegatecall` |
| `/api/mcp-tool-schema-prompt-injection-auditor` | `mcp_tool_schema_prompt_injection_auditor` | `$0.02` | Deterministic MCP `tools/list` auditor detecting tool-poisoning prompt injections, zero-width Unicode chars, and secret-exfiltration parameters |
| `/api/webhook-hmac-replay-config-auditor` | `webhook_hmac_replay_config_auditor` | `$0.01` | Deterministic webhook config auditor for HTTPS enforcement, SSRF private-IP targets, HMAC-SHA256 signing, constant-time compare, and replay TTL |

## New in v2.10.0 (MCP Audit, Dockerfile CIS, OpenAPI Breaking-Change, Solidity Gas & llms.txt)
| Endpoint | MCP Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/mcp-server-audit` | `mcp_server_audit` | `$0.05` | SSRF-safe remote MCP server & `server.json` manifest auditor: JSON-RPC initialize, tools/list, schema & annotation coverage, latency & x402 readiness |
| `/api/dockerfile-security-audit` | `dockerfile_security_audit` | `$0.05` | Static CIS Docker Benchmark, hardcoded secret, root user, `curl\|sh`, risky port & apt/pip image bloat security auditor |
| `/api/openapi-lint-audit` | `openapi_lint_audit` | `$0.05` | OpenAPI 3.x schema completeness, OWASP API security & optional `baselineUrl` breaking-change diff auditor |
| `/api/solidity-gas-audit` | `solidity_gas_audit` | `$0.08` | Static Solidity smart-contract SWC-107 reentrancy, `tx.origin`, unchecked calls, access-control & gas optimization auditor |
| `/api/llms-txt-audit` | `llms_txt_audit` | `$0.05` | Domain `llmstxt.org` (`/llms.txt`, `/llms-full.txt`), token estimate, `robots.txt` AI crawler matrix & `/.well-known/x402` agent readiness auditor |

## New in v2.9.0 (EVM Gas, DeFi TVL, Solana Priority Fees, Rust Crates & HTTP Redirects)
| Endpoint | MCP Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/evm-gas-fee-oracle` | `evm_gas_fee_oracle` | `$0.02` | Live Base, Ethereum, Arbitrum, Optimism & Polygon EIP-1559 gas/priority fee oracle with Gwei tiers & USD tx cost estimates |
| `/api/defi-protocol-tvl-audit` | `defi_protocol_tvl_audit` | `$0.05` | Live DeFiLlama protocol TVL, 7d/30d drawdown, chain concentration, mcap/TVL & audit stability risk score |
| `/api/solana-priority-fee-oracle` | `solana_priority_fee_oracle` | `$0.02` | Live Solana mainnet-beta slot, TPS & microLamports/CU priority fee percentiles (p50/p75/p90) with SOL/USD cost tiers |
| `/api/crate-rust-pkg-audit` | `crate_rust_pkg_audit` | `$0.05` | Live crates.io & OSV.dev Rust package supply-chain, yanked ratio, MSRV & RUSTSEC/CVE vulnerability trust auditor |
| `/api/http-redirect-chain-audit` | `http_redirect_chain_audit` | `$0.05` | SSRF-safe hop-by-hop HTTPS redirect chain, HTTPS→HTTP downgrade, redirect loop, cross-domain hop & HSTS auditor |

## New in v2.8.0 (EVM Proxy, Solana Rug-Check, OSV CVE, DeFi Liquidity & x402 Conformance)
| Endpoint | MCP Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/evm-proxy-source-audit` | `evm_proxy_source_audit` | `$0.10` | Base & Ethereum EIP-1967/1167 proxy slots, Blockscout/Sourcify verified source, compiler & privileged ABI auditor |
| `/api/solana-holders-rugcheck` | `solana_holders_rugcheck` | `$0.10` | Solana SPL top-holders concentration (top-1/5/10/20 %, HHI whale index) & mint/freeze authority rug-check |
| `/api/osv-dependency-cve-audit` | `osv_dependency_cve_audit` | `$0.10` | Live OSV.dev CVE/GHSA vulnerability scanner for npm/PyPI/crates.io/Go packages or GitHub repo manifests |
| `/api/defi-pool-liquidity-quote` | `defi_pool_liquidity_quote` | `$0.05` | Live DexScreener pool liquidity, 24h volume, buy/sell skew & constant-product slippage quote for EVM/Solana tokens |
| `/api/x402-facilitator-conformance` | `x402_facilitator_conformance` | `$0.05` | Full-stack x402 v2 discovery, HTTP 402/HEAD 405 route probe & facilitator health conformance suite |

## New in v2.7.0 (Web3, DevSecOps & GEO AI-Agent APIs)
| Endpoint | MCP Tool | Price (Base USDC) | Description |
|---|---|---:|---|
| `/api/evm-wallet-risk-audit` | `evm_wallet_risk_audit` | `$0.05` | Base & Ethereum wallet/contract risk audit: EOA vs contract, EIP-1167/1967 proxy, bytecode flags, ETH/USDC balances, nonce |
| `/api/solana-token-audit` | `solana_token_audit` | `$0.05` | Solana mainnet SPL & Token-2022 mint/account audit: `mintAuthority`, `freezeAuthority`, `permanentDelegate`, supply & verdict |
| `/api/github-pr-security-audit` | `github_pr_security_audit` | `$0.10` | GitHub PR diff security & supply-chain scanner: hardcoded secrets, `eval`/shell sinks, `.github/workflows` & dependency drift |
| `/api/evm-abi-selector-decode` | `evm_abi_selector_decode` | `$0.02` | Smart contract 4-byte selector & ABI calldata decoder (local + OpenChain) with unlimited ERC-20/NFT approval risk flags |
| `/api/geo-ai-readiness-audit` | `geo_ai_readiness_audit` | `$0.05` | GEO & AI-agent readiness audit: `llms.txt`, `llms-full.txt`, AI crawler matrix (`GPTBot`/`ClaudeBot`/`PerplexityBot`), JSON-LD, `agent.json`, `x402` |

## Core Paid Catalog (29 Additional Base USDC Routes — 34 Total in v2.8.0)
| Endpoint | Price (Base USDC) | Category | Description |
|---|---:|---|---|
| `/api/evm-wallet-risk-audit` | `$0.05` | Web3 / Risk | Base & Ethereum wallet & smart contract risk audit |
| `/api/solana-token-audit` | `$0.05` | Web3 / Risk | Solana SPL & Token-2022 mint/account risk audit |
| `/api/github-pr-security-audit` | `$0.10` | DevSecOps | GitHub Pull Request diff security & supply-chain audit |
| `/api/evm-abi-selector-decode` | `$0.02` | Web3 / Dev | EVM 4-byte selector & calldata decoder with approval risk flags |
| `/api/geo-ai-readiness-audit` | `$0.05` | GEO / AI | Generative Engine Optimization & AI-agent readiness audit |
| `/api/jwt-security-audit` | `$0.05` | Security | Zero-trust JWT header & claims auditor (`alg=none`, weak HS*, `jku`/`x5u`, PII) |
| `/api/cron-explain` | `$0.02` | DevOps | 5-field cron validator, English explainer, next 5 UTC runs & POSIX gotchas |
| `/api/cors-preflight-audit` | `$0.05` | Security | CORS preflight & origin-reflection vulnerability probe |
| `/api/security-txt-audit` | `$0.05` | Compliance | RFC 9116 `/.well-known/security.txt` & PGP signature audit |
| `/api/csp-policy-audit` | `$0.05` | Security | Content-Security-Policy XSS & clickjacking bypass analyzer |
| `/api/dns-tls-audit` | `$0.05` | Infra | DNS (A/AAAA/MX/NS/SPF/DMARC/CAA), TLS validity & HTTPS headers audit |
| `/api/repo-audit` | `$0.10` | Supply Chain | GitHub repository trust score (0–100): SPDX license, freshness, releases, `SECURITY.md` |
| `/api/x402-probe` | `$0.05` | x402 | Probes any public URL for HTTP 402, `PAYMENT-REQUIRED` decode & latency |
| `/api/headers-security-audit` | `$0.05` | Security | Deep HSTS, CSP, X-Frame-Options, COOP/COEP/CORP & Set-Cookie audit (A–F) |
| `/api/robots-llms-audit` | `$0.05` | AI / SEO | Audits `robots.txt`, `sitemap.xml`, `llms.txt`, `ai-plugin.json`, `agent.json` & `.well-known/x402` |
| `/api/ssl-cert-inspect` | `$0.05` | Infra | X.509/TLS certificate & chain inspection: SANs, expiry, cipher suite, OCSP |
| `/api/openapi-lint` | `$0.10` | API | Validates & security-audits OpenAPI/Swagger JSON specs & auth schemes |
| `/api/rdap-domain-audit` | `$0.05` | Infra | RDAP domain age, registrar, expiry, DNSSEC & EPP lock flags |
| `/api/email-auth-audit` | `$0.05` | Security | Email anti-spoofing audit (SPF, DMARC, MX, MTA-STS, TLS-RPT, BIMI) |
| `/api/npm-pkg-audit` | `$0.05` | Supply Chain | npm package age, maintainers, deprecation, license & trust score |
| `/api/pypi-pkg-audit` | `$0.05` | Supply Chain | PyPI package releases, license, Python versions, yanked check & trust score |
| `/api/github-repo-health` | `$0.10` | Supply Chain | GitHub community profile, contributor bus-factor & engineering health score |
| `/api/seo-meta-audit` | `$0.05` | SEO | Title, meta description, canonical, H1, Open Graph, Twitter Card & JSON-LD audit |
| `/api/webhook-security-audit` | `$0.05` | Security | HTTPS webhook receiver probe (TLS, unsigned POST rejection, HSTS, rate limits) |
| `/api/json-schema-audit` | `$0.05` | API | JSON Schema dialect, depth, property docs, `additionalProperties` & ReDoS hints |
| `/api/sitemap-robots-crawl` | `$0.05` | SEO | Deep `robots.txt` & XML sitemap crawl analyzer (`lastmod`, `http://` leaks) |
| `/api/github-release` | `$0.001` | Developer | Latest public GitHub repository release metadata & assets |
| `/api/digest` & `/` | `$0.001` | Utility | Machine-paid deterministic public-data digest |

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

## Free 10s Live Mini-Audit & Instant Paid Audits (<60s Webhook Fulfillment)
- **Free 10-Second Live TLS, Security Headers, Speed & SEO Mini-Audit**: [https://fored.id/audit](https://fored.id/audit) — enter any URL (or `POST https://fored.id/api/mini-audit`) to get your top 3 real issues immediately with zero signup (`fored.id` itself scores **100/100 Grade A**, 13/13 checks).
- **Instant Automated Full 17-Point Audit Report (`299 UAH / ~$6.60`)**: [https://fored.id/audit](https://fored.id/audit) — instant Monobank Acquiring checkout (card / Apple Pay / Google Pay) with OpenSSL ECDSA SHA-256 `X-Sign` webhook auto-fulfillment in **<60 seconds** (full 17-point TLS, headers, CSP/CORS, cookies, SPF/DMARC, exposed dotfiles, SEO + Nginx/Caddy fixes in HTML & `.md`), or pay per-call in Base USDC via `https://x402.fored.id/`.
- **24h Manual Express Technical / API / Security Audit (`1,500 UAH / $33`)**: [https://fored.id/audit](https://fored.id/audit) — direct senior engineer review of API auth, rate limits, webhooks, payment/DB integrity & prioritized fixes.
- **Live Benchmark CLI Gist**: [https://gist.github.com/foredstudio/86b11b98431555d49b8623fa1506c648](https://gist.github.com/foredstudio/86b11b98431555d49b8623fa1506c648) · [Quick-Scan Gist](https://gist.github.com/foredstudio/224afaa62343cacbec6c4dc3d4aa6ffd)
- **Live Before/After Security Guide (`dev.to`)**: [From 49/100 (Grade F) to 100/100 (Grade A) in 6 Lines: Live HTTP Security Benchmarks + Instant 17-Point Audit](https://dev.to/0000fored/from-49100-grade-f-to-100100-grade-a-in-6-lines-live-http-security-benchmarks-instant-26d1)
- **Walkthrough (`curl` + MCP setup)**: [Shipping 16 Pay-Per-Call Security Audit APIs Over HTTP 402 (Base USDC) and Remote MCP (dev.to)](https://dev.to/0000fored/shipping-16-pay-per-call-security-audit-apis-over-http-402-base-usdc-and-remote-mcp-3i32)
- **Glama Directory Listing**: [https://glama.ai/mcp/servers/foredstudio/oleg-x402-tools](https://glama.ai/mcp/servers/foredstudio/oleg-x402-tools)

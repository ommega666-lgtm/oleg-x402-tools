Most production sites — even well-known engineering sites — fail basic HTTP security header checks simply because nobody audits them until a pentest or browser warning hits.

Earlier today we ran our own **free 10-second live mini-audit** ([https://fored.id/audit](https://fored.id/audit)) against our own landing domain `fored.id` — and caught ourselves red-handed: **49/100 (Grade F)** due to six missing response headers.

Fixing it took **6 lines of Flask middleware** and jumped the live score from **49/100 (F)** to **100/100 (A)** in under two minutes. Below are the real live benchmarks we captured today, the exact drop-in fixes for Flask / Nginx / Caddy, and how we wired instant `<60s` 17-point audit fulfillment over signed Monobank webhooks and Base USDC (`x402`).

## Live 10-Second Benchmark Results (Captured via `POST https://fored.id/api/mini-audit`)

Every scan below ran live in under 1 second with zero signup and SSRF IP-range filtering:

| Domain | Score / Grade | Checks Passed | TTFB | TLS / Cert | Top Live Finding |
|---|---:|---:|---:|---|---|
| `fored.id` *(before fix)* | **49/100 (F)** | 7 / 13 | 149 ms | TLSv1.3 (39d) | Missing CSP, HSTS, `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` |
| `fored.id` *(after 6-line fix)* | **100/100 (A)** | 13 / 13 | 254 ms | TLSv1.3 (39d) | 0 surface issues detected |
| `news.ycombinator.com` | **82/100 (B)** | 10 / 13 | 610 ms | TLSv1.3 (73d) | Suboptimal `<title>` (11 chars), missing meta description, missing `Permissions-Policy` |
| `httpbin.org` | **38/100 (F)** | 5 / 13 | 432 ms | TLSv1.3 (56d) | Missing CSP, HSTS, Clickjacking protection (`X-Frame-Options` / `frame-ancestors`) |
| `example.com` | **35/100 (F)** | 5 / 13 | 121 ms | TLSv1.3 (75d) | Missing CSP, HSTS, `X-Content-Type-Options: nosniff` |

You can test your own domain right now in the browser at **[https://fored.id/audit](https://fored.id/audit)** or from your terminal:

```bash
curl -sS -X POST https://fored.id/api/mini-audit \
  -H "Content-Type: application/json" \
  -d '{"url":"https://your-site.com"}' | jq '{score, grade, checks_passed, checks_total, ttfb_ms, top_issues}'
```

## The 6-Line Flask Fix (49/100 F → 100/100 A)

```python
@app.after_request
def add_security_headers(response):
    response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload")
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'self';"
    )
    return response
```

### Equivalent Nginx & Caddy Drop-Ins

**Nginx (`server {}`):**
```nginx
server_tokens off;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
add_header Content-Security-Policy "default-src 'self'; object-src 'none'; frame-ancestors 'self';" always;
location ~ /\.(env|git) { deny all; return 404; }
```

**Caddy (`Caddyfile`):**
```caddyfile
header {
    -Server
    Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
    X-Content-Type-Options "nosniff"
    X-Frame-Options "SAMEORIGIN"
    Referrer-Policy "strict-origin-when-cross-origin"
    Permissions-Policy "geolocation=(), microphone=(), camera=()"
    Content-Security-Policy "default-src 'self'; object-src 'none'; frame-ancestors 'self';"
}
@dotfiles path /.env /.git*
respond @dotfiles 404
```

## Going Deeper: Instant 17-Point Report (<60s) via Monobank or Base USDC (x402)

The free 10-second scan surfaces your top 3 surface issues. When you want the full **17-point check** — including **CORS origin-reflection probing**, **Set-Cookie flags (`Secure`/`HttpOnly`/`SameSite`)**, **DNS anti-spoofing (`SPF`/`DMARC`/`DKIM`/`MX`)**, **`/.env` & `/.git/HEAD` exposure**, **`robots.txt`/`sitemap.xml`/`llms.txt` AI readiness**, plus downloadable Markdown and ready-to-paste Nginx/Caddy configs — there are two instant payment rails:

1. **Instant Card / Apple Pay / Google Pay (`299 UAH / ~$6.60`)** at **[https://fored.id/audit](https://fored.id/audit)**:
   - Checkout creates a Monobank Acquiring invoice.
   - On payment, our webhook verifies Monobank's **ECDSA SHA-256 `X-Sign`** header via OpenSSL, persists idempotently in SQLite WAL, executes all 17 live checks, and unlocks your private HTML + `.md` report URL automatically in **under 60 seconds**.
   - Need a manual senior engineer review of API auth, rate-limits, webhooks, and DB integrity? Select the **24h Express Technical Audit (`1,500 UAH / $33`)** on the same page.
2. **Pay-Per-Call in Base Mainnet USDC (HTTP 402, No API Key)** at **[https://x402.fored.id/](https://x402.fored.id/)**:
   - Call 90+ specialized endpoints (`$0.02–$0.10` USDC per call) or wire our Remote Streamable HTTP MCP server (`https://x402.fored.id/mcp`) directly into Claude, Cursor, or Codex.

Try scanning your production domain at **[https://fored.id/audit](https://fored.id/audit)** — and drop your score or any header edge cases in the comments!

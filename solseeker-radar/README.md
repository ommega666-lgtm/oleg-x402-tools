# SolSeeker Radar

**Solana Mobile Seeker Pre-Trade Token Safety Radar, Live CoinGecko / GeckoTerminal Risk Engine & MWA One-Tap Swap Companion.**

Built for **Superteam Earn × CoinGecko Long Tail Hackathon — Seeker Mobile Apps Track ($16,442 Pool, Dec 2026)**.

## Live Links
- **Installable Android APK (GitHub Release)**: [https://github.com/foredstudio/oleg-x402-tools/releases/download/solseeker-radar-v1.0.0/solseeker-radar-v1.0.0.apk](https://github.com/foredstudio/oleg-x402-tools/releases/download/solseeker-radar-v1.0.0/solseeker-radar-v1.0.0.apk)
- **Live Mobile PWA**: [https://foredstudio.github.io/oleg-x402-tools/solseeker-radar/](https://foredstudio.github.io/oleg-x402-tools/solseeker-radar/)
- **Demo Video (MP4)**: [https://foredstudio.github.io/oleg-x402-tools/solseeker-radar/demo-solseeker-radar.mp4](https://foredstudio.github.io/oleg-x402-tools/solseeker-radar/demo-solseeker-radar.mp4)
- **Source Code**: [https://github.com/foredstudio/solseeker-radar](https://github.com/foredstudio/oleg-x402-tools/tree/main/solseeker-radar)

## How CoinGecko API Is Used
- **Live Token Pool Discovery** (`/api/v2/networks/solana/tokens/{mint}/pools`) — fetches real-time Raydium, Orca, and Meteora pool liquidity (`reserve_in_usd`), 24h volume, FDV, price change, and buy/sell order-flow counts to compute a deterministic **0–100 Safety Score** (`A+`–`F`, `ALLOW` / `WARN` / `BLOCK`) with `[E1]–[E5]` evidence cards.
- **Trending Solana Pools Radar** (`/api/v2/networks/solana/trending_pools`) — streams live trending Solana tokens for mobile discovery with instant rug/wash-volume screening.

## How Solana Mobile (MWA / Seeker) Is Used
- Native Android APK (`android/app/src/main/java/id/fored/solseekerradar/MainActivity.kt`) exposes `SeekerBridge.connectMWA()` to launch the **Solana Mobile Wallet Adapter (`solana-wallet://v1/associate/local?cluster=mainnet-beta`)** intent directly into Seeker Seed Vault / Phantom / Solflare.
- Generates **Solana Actions (Blink v2.1.3)** payloads and one-tap **Jupiter Swap** (`jup.ag/swap/USDC-{mint}`) + **Solscan** deep links after verifying pool slippage and SPL safety.

## Quickstart & Tests
```bash
npm test          # 12/12 unit + live CoinGecko/GeckoTerminal API tests
npm run check SOL # Live pre-trade safety report
npm run trending  # Top 5 trending Solana pools scored
npm run blink JUP # Solana Actions Blink v2.1.3 payload
```

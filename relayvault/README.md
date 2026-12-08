# RelayVault

**On-chain HTTP 402 (x402) API Metering, Scoped Agent Credit Vaults & Replay-Protected Usage Receipts on Gno.land**

Built for the **Gnome Tavern Hackathon | Gno.land** (`onyx-1` testnet, Gno `v1.8.1` Interrealm v2).

## Problem

Autonomous AI agents paying per API call over HTTP 402 (`x402`) need a safe way to settle micropayments without exposing unbounded hot-wallet keys or risking double-charge replays.

## Solution

**RelayVault** is a zero-dependency Gno.land realm (`gno.land/r/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj/relayvault`) that provides:

1. **Metered API Directory (`RegisterEndpoint`, `SetEndpointActive`)**: Providers register pay-per-request routes with validated slugs, descriptions, and `ugnot` pricing.
2. **Scoped Agent Credit Vaults (`Deposit`, `ConfigureVault`, `Withdraw`)**: Payers escrow `ugnot` with a strict `MaxPerCall` spending cap, an optional delegated `Operator` key, and an emergency `Paused` kill-switch.
3. **Invariant-Checked Escrow Accounting**: Tracks `totalEscrowed` against `banker.NewReadonlyBanker().GetCoin(cur.Address(), "ugnot")` so repeated top-ups credit only the exact net deposit delta.
4. **Atomic Replay-Protected Settlement (`ConsumeReceipt`)**: Enforces caller authorization (owner or delegated operator), endpoint liveness, pause state, `MaxPerCall` cap, balance sufficiency, and unique `requestID` replay rejection before settling `ugnot` directly to the provider via `banker.BankerTypeRealmSend`.
5. **Interactive `gnoweb` UI (`Render`)**: Native Markdown dashboard (`/`, `:receipts`, `:vault/<address>`) with live telemetry, API directory, and reverse-chronological receipt ledger.

## Test Verification (`gno test -v .` — 10/10 PASS)

```text
=== RUN   TestRegisterAndUpdateEndpoint        --- PASS (798,713 gas)
=== RUN   TestInvalidSlugAndPriceRejected      --- PASS (600,299 gas)
=== RUN   TestDepositAndConsumeByOperator      --- PASS (1,280,627 gas)
=== RUN   TestReplayProtectionPanics           --- PASS (1,153,759 gas)
=== RUN   TestCapAndUnauthorizedRejection      --- PASS (1,314,202 gas)
=== RUN   TestInsufficientBalanceRejected      --- PASS (1,003,585 gas)
=== RUN   TestPauseEndpointRejectsConsume      --- PASS (1,017,116 gas)
=== RUN   TestPauseAndWithdraw                 --- PASS (1,165,915 gas)
=== RUN   TestTopUpExistingVault               --- PASS (997,203 gas)
=== RUN   TestRenderViews                      --- PASS (5,602,264 gas)
ok      .       3.19s
```

## Quick Start

```bash
# Run full Gno unit test suite (Gno v1.8.1)
gno test -v .

# Deploy to Gno.land Onyx Testnet (after funding via https://faucet.gno.land/)
./deploy.sh
```

## Links

- **Repository**: https://github.com/foredstudio/relayvault
- **Live Preview & Demo Video**: https://foredstudio.github.io/relayvault/
- **Target Testnet Realm**: `gno.land/r/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj/relayvault` (`onyx-1`)

## License

MIT

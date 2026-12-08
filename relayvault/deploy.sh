#!/usr/bin/env bash
set -euo pipefail
# Deploy RelayVault realm to Gno.land Onyx Testnet (onyx-1)
# Prerequisite: fund g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj via https://faucet.gno.land/
GNOKEY="${GNOKEY:-$PWD/.tools/bin/gnokey}"
GNOHOME="${GNOHOME:-$PWD/.tools/home}"
KEY="${KEY:-relayvault_test}"
REMOTE="${REMOTE:-https://rpc.onyx.testnets.gno.land:443}"
CHAIN_ID="${CHAIN_ID:-onyx-1}"
PKG_PATH="gno.land/r/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj/relayvault"

echo "Checking balance..."
"$GNOKEY" query bank/balances/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj -remote "$REMOTE"

echo "Deploying $PKG_PATH to $CHAIN_ID..."
printf "\n" | "$GNOKEY" maketx addpkg \
  -pkgpath "$PKG_PATH" \
  -pkgdir "$PWD" \
  -gas-fee 1000000ugnot \
  -gas-wanted 5000000 \
  -broadcast \
  -chainid "$CHAIN_ID" \
  -remote "$REMOTE" \
  -insecure-password-stdin \
  -home "$GNOHOME" \
  "$KEY"

echo "Live URL: https://onyx.testnets.gno.land/r/g1sxkns7k6w27cf7czm6s6eujlyzzx3r4yqpddgj/relayvault"

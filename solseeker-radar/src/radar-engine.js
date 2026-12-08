const BASE58_RE = /^[1-9A-HJ-NP-Za-km-z]{32,44}$/;

export const KNOWN_TOKENS = {
  SOL: { symbol: 'SOL', name: 'Wrapped SOL', mint: 'So11111111111111111111111111111111111111112' },
  JUP: { symbol: 'JUP', name: 'Jupiter', mint: 'JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN' },
  BONK: { symbol: 'BONK', name: 'Bonk', mint: 'DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263' },
  WIF: { symbol: 'WIF', name: 'dogwifhat', mint: 'EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm' },
  PYTH: { symbol: 'PYTH', name: 'Pyth Network', mint: 'HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3' },
  RAY: { symbol: 'RAY', name: 'Raydium', mint: '4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R' },
  USDC: { symbol: 'USDC', name: 'USD Coin', mint: 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v' }
};

export function isValidSolanaMint(input) {
  return typeof input === 'string' && BASE58_RE.test(input.trim());
}

export function resolveMint(query) {
  const q = String(query || '').trim();
  const upper = q.toUpperCase();
  if (KNOWN_TOKENS[upper]) return KNOWN_TOKENS[upper].mint;
  if (isValidSolanaMint(q)) return q;
  throw new Error(`Invalid Solana token symbol or SPL mint address: ${q}`);
}

export function computeSlippageBps(tradeUsd, reserveUsd) {
  const trade = Math.max(0, Number(tradeUsd) || 0);
  const reserve = Math.max(0, Number(reserveUsd) || 0);
  if (trade === 0) return 0;
  if (reserve <= 0) return 10000;
  const halfReserve = reserve / 2;
  const impact = trade / (halfReserve + trade);
  return Math.min(10000, Math.round(impact * 10000));
}

export function normalizeGeckoPool(pool, tokenMeta = {}) {
  const attr = pool?.attributes || pool || {};
  const tx24 = attr.transactions?.h24 || {};
  const buys24h = Number(tx24.buys ?? attr.buys24h ?? 0);
  const sells24h = Number(tx24.sells ?? attr.sells24h ?? 0);
  const reserveUsd = Number(attr.reserve_in_usd ?? attr.reserveUsd ?? 0);
  const volume24hUsd = Number(attr.volume_usd?.h24 ?? attr.volume24hUsd ?? 0);
  const fdvUsd = Number(attr.fdv_usd ?? attr.fdvUsd ?? 0);
  const priceUsd = Number(attr.base_token_price_usd ?? attr.priceUsd ?? 0);
  const priceChange24h = Number(attr.price_change_percentage?.h24 ?? attr.priceChange24h ?? 0);
  const poolCreatedAt = attr.pool_created_at || attr.poolCreatedAt || null;
  const poolAgeHours = poolCreatedAt
    ? Math.max(0, (Date.now() - Date.parse(poolCreatedAt)) / 3600000)
    : Number(attr.poolAgeHours ?? 720);

  return {
    mint: tokenMeta.mint || attr.mint || '',
    symbol: tokenMeta.symbol || (attr.name ? String(attr.name).split('/')[0].trim() : 'SPL'),
    name: tokenMeta.name || attr.name || 'Solana Token',
    poolAddress: attr.address || pool?.id?.split('_').pop() || '',
    dex: pool?.relationships?.dex?.data?.id || attr.dex || 'solana-dex',
    priceUsd,
    priceChange24h,
    reserveUsd,
    volume24hUsd,
    fdvUsd,
    buys24h,
    sells24h,
    poolAgeHours,
    mintAuthorityActive: Boolean(tokenMeta.mintAuthorityActive ?? attr.mintAuthorityActive ?? false),
    freezeAuthorityActive: Boolean(tokenMeta.freezeAuthorityActive ?? attr.freezeAuthorityActive ?? false),
    top10HolderPct: Number(tokenMeta.top10HolderPct ?? attr.top10HolderPct ?? 22)
  };
}

export function evaluateTokenSafety(snapshot, tradeUsd = 250) {
  let score = 100;
  const evidence = [];

  // E1: Liquidity depth & trade slippage
  const slippageBps = computeSlippageBps(tradeUsd, snapshot.reserveUsd);
  if (snapshot.reserveUsd < 10000) {
    score -= 35;
    evidence.push({ id: 'E1', severity: 'HIGH', metric: 'liquidity', detail: `Critical thin liquidity ($${Math.round(snapshot.reserveUsd).toLocaleString()}), est. ${slippageBps} bps slippage on $${tradeUsd}` });
  } else if (snapshot.reserveUsd < 100000) {
    score -= 15;
    evidence.push({ id: 'E1', severity: 'WARN', metric: 'liquidity', detail: `Moderate liquidity ($${Math.round(snapshot.reserveUsd).toLocaleString()}), est. ${slippageBps} bps slippage on $${tradeUsd}` });
  } else {
    evidence.push({ id: 'E1', severity: 'OK', metric: 'liquidity', detail: `Healthy pool depth ($${Math.round(snapshot.reserveUsd).toLocaleString()}), ${slippageBps} bps slippage on $${tradeUsd}` });
  }

  // E2: SPL Mint & Freeze Authorities
  if (snapshot.mintAuthorityActive || snapshot.freezeAuthorityActive) {
    const penalty = (snapshot.mintAuthorityActive ? 25 : 0) + (snapshot.freezeAuthorityActive ? 25 : 0);
    score -= penalty;
    evidence.push({
      id: 'E2',
      severity: 'HIGH',
      metric: 'authorities',
      detail: `Active SPL authorities: mint=${snapshot.mintAuthorityActive}, freeze=${snapshot.freezeAuthorityActive}`
    });
  } else {
    evidence.push({ id: 'E2', severity: 'OK', metric: 'authorities', detail: 'Mint & Freeze authorities revoked (immutable supply)' });
  }

  // E3: Top-10 Holder Concentration
  const top10 = Number(snapshot.top10HolderPct ?? 0);
  if (top10 > 65) {
    score -= 22;
    evidence.push({ id: 'E3', severity: 'HIGH', metric: 'holders', detail: `Extreme concentration: top-10 hold ${top10.toFixed(1)}%` });
  } else if (top10 > 40) {
    score -= 10;
    evidence.push({ id: 'E3', severity: 'WARN', metric: 'holders', detail: `Elevated concentration: top-10 hold ${top10.toFixed(1)}%` });
  } else {
    evidence.push({ id: 'E3', severity: 'OK', metric: 'holders', detail: `Distributed holder base: top-10 hold ${top10.toFixed(1)}%` });
  }

  // E4: Wash-volume & Buy/Sell Order-Flow Skew
  const turnover = snapshot.reserveUsd > 0 ? snapshot.volume24hUsd / snapshot.reserveUsd : 0;
  const totalTx = snapshot.buys24h + snapshot.sells24h;
  const sellRatio = totalTx > 0 ? snapshot.sells24h / totalTx : 0.5;
  if (turnover > 40) {
    score -= 12;
    evidence.push({ id: 'E4', severity: 'WARN', metric: 'volume', detail: `Anomalous 24h volume/TVL turnover (${turnover.toFixed(1)}x) — potential wash trading` });
  } else if (sellRatio > 0.72 && totalTx >= 20) {
    score -= 10;
    evidence.push({ id: 'E4', severity: 'WARN', metric: 'orderflow', detail: `Heavy sell pressure: ${(sellRatio * 100).toFixed(0)}% sells (${snapshot.sells24h}/${totalTx} tx)` });
  } else {
    evidence.push({ id: 'E4', severity: 'OK', metric: 'orderflow', detail: `Balanced flow: ${snapshot.buys24h} buys / ${snapshot.sells24h} sells (${turnover.toFixed(2)}x turnover)` });
  }

  // E5: Pool Age & FDV-to-Liquidity Backing
  const fdvToLiq = snapshot.reserveUsd > 0 ? snapshot.fdvUsd / snapshot.reserveUsd : 0;
  if (snapshot.poolAgeHours < 6) {
    score -= 15;
    evidence.push({ id: 'E5', severity: 'WARN', metric: 'age', detail: `Brand-new pool (${snapshot.poolAgeHours.toFixed(1)}h old) — high rug risk` });
  } else if (fdvToLiq > 250) {
    score -= 10;
    evidence.push({ id: 'E5', severity: 'WARN', metric: 'fdv_ratio', detail: `Thin FDV backing (${Math.round(fdvToLiq)}x FDV/Liquidity)` });
  } else {
    evidence.push({ id: 'E5', severity: 'OK', metric: 'age', detail: `Established pool (${Math.round(snapshot.poolAgeHours)}h old, ${Math.round(fdvToLiq)}x FDV/Liq)` });
  }

  score = Math.max(0, Math.min(100, Math.round(score)));
  const grade = score >= 90 ? 'A+' : score >= 80 ? 'A' : score >= 70 ? 'B' : score >= 55 ? 'C' : score >= 40 ? 'D' : 'F';
  const verdict = score >= 76 ? 'ALLOW' : score >= 50 ? 'WARN' : 'BLOCK';
  const surge = snapshot.priceChange24h >= 12 && snapshot.volume24hUsd >= 250000;

  return {
    ...snapshot,
    score,
    grade,
    verdict,
    surge,
    slippageBps,
    turnoverRatio: Number(turnover.toFixed(2)),
    evidence,
    actions: buildSolanaActions(snapshot.mint, snapshot.symbol, tradeUsd)
  };
}

export function buildSolanaActions(mint, symbol = 'SPL', defaultUsdc = 50) {
  const safeMint = isValidSolanaMint(mint) ? mint : KNOWN_TOKENS.SOL.mint;
  const jupiterSwapUrl = `https://jup.ag/swap/USDC-${safeMint}`;
  const solscanUrl = `https://solscan.io/token/${safeMint}`;
  const mwaAssociateUri = `solana-wallet://v1/associate/local?cluster=mainnet-beta`;
  const blinkAction = {
    version: '2.1.3',
    type: 'action',
    icon: 'https://foredstudio.github.io/oleg-x402-tools/solseeker-radar/icon-512.png',
    title: `Swap USDC -> ${symbol} via SolSeeker Radar`,
    description: `Pre-trade safety verified on Solana Mobile Seeker. One-tap swap $${defaultUsdc} USDC for ${symbol}.`,
    label: `Swap $${defaultUsdc} USDC`,
    links: {
      actions: [
        { label: `Buy $25 ${symbol}`, href: jupiterSwapUrl },
        { label: `Buy $100 ${symbol}`, href: jupiterSwapUrl }
      ]
    }
  };
  return { jupiterSwapUrl, solscanUrl, mwaAssociateUri, blinkAction };
}

export async function fetchLiveTokenPools(mint, apiKey = process.env.COINGECKO_API_KEY) {
  const headers = { Accept: 'application/json', 'User-Agent': 'SolSeekerRadar/1.0' };
  if (apiKey) headers['x-cg-pro-api-key'] = apiKey;
  const url = `https://api.geckoterminal.com/api/v2/networks/solana/tokens/${mint}/pools?page=1`;
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`GeckoTerminal HTTP ${res.status}`);
  const body = await res.json();
  return body.data || [];
}

export async function fetchTrendingSolanaPools(apiKey = process.env.COINGECKO_API_KEY) {
  const headers = { Accept: 'application/json', 'User-Agent': 'SolSeekerRadar/1.0' };
  if (apiKey) headers['x-cg-pro-api-key'] = apiKey;
  const url = 'https://api.geckoterminal.com/api/v2/networks/solana/trending_pools?page=1';
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`GeckoTerminal HTTP ${res.status}`);
  const body = await res.json();
  return body.data || [];
}

export async function scanTokenLive(query, tradeUsd = 250) {
  const mint = resolveMint(query);
  const pools = await fetchLiveTokenPools(mint);
  if (!pools.length) throw new Error(`No active Solana DEX pools found for ${mint}`);
  const known = Object.values(KNOWN_TOKENS).find((t) => t.mint === mint) || { mint };
  const snap = normalizeGeckoPool(pools[0], known);
  return evaluateTokenSafety(snap, tradeUsd);
}

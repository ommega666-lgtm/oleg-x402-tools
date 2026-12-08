import test from 'node:test';
import assert from 'node:assert/strict';
import {
  isValidSolanaMint,
  resolveMint,
  computeSlippageBps,
  normalizeGeckoPool,
  evaluateTokenSafety,
  buildSolanaActions,
  KNOWN_TOKENS,
  scanTokenLive
} from '../src/radar-engine.js';

test('1. validates authentic Base58 SPL mint addresses', () => {
  assert.equal(isValidSolanaMint(KNOWN_TOKENS.SOL.mint), true);
  assert.equal(isValidSolanaMint(KNOWN_TOKENS.BONK.mint), true);
  assert.equal(isValidSolanaMint('0x1234567890abcdef'), false);
  assert.equal(isValidSolanaMint('short'), false);
});

test('2. resolves known symbols and arbitrary SPL mints', () => {
  assert.equal(resolveMint('jup'), KNOWN_TOKENS.JUP.mint);
  assert.equal(resolveMint(KNOWN_TOKENS.WIF.mint), KNOWN_TOKENS.WIF.mint);
  assert.throws(() => resolveMint('INVALID_MINT_0OIl'));
});

test('3. computes constant-product slippage in bps accurately', () => {
  assert.equal(computeSlippageBps(0, 100000), 0);
  assert.equal(computeSlippageBps(500, 0), 10000);
  assert.equal(computeSlippageBps(500, 100000), 99);
});

test('4. grades deep blue-chip Solana pool as ALLOW / A+', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'SOL / USDC',
      address: 'pool1',
      base_token_price_usd: '185.20',
      reserve_in_usd: '12500000',
      volume_usd: { h24: '42000000' },
      fdv_usd: '90000000000',
      price_change_percentage: { h24: '4.5' },
      transactions: { h24: { buys: 4200, sells: 3900 } }
    }
  }, { mint: KNOWN_TOKENS.SOL.mint, symbol: 'SOL', top10HolderPct: 18, mintAuthorityActive: false, freezeAuthorityActive: false });
  const res = evaluateTokenSafety(snap, 250);
  assert.equal(res.verdict, 'ALLOW');
  assert.equal(res.grade, 'A+');
  assert.equal(res.evidence.length, 5);
});

test('5. blocks rug-risk token with active mint+freeze authority and thin liquidity', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'RUG / SOL',
      reserve_in_usd: '3200',
      volume_usd: { h24: '180000' },
      fdv_usd: '5000000',
      price_change_percentage: { h24: '-45' },
      transactions: { h24: { buys: 8, sells: 92 } },
      pool_created_at: new Date(Date.now() - 2 * 3600000).toISOString()
    }
  }, { mint: KNOWN_TOKENS.BONK.mint, symbol: 'RUG', top10HolderPct: 82, mintAuthorityActive: true, freezeAuthorityActive: true });
  const res = evaluateTokenSafety(snap, 500);
  assert.equal(res.verdict, 'BLOCK');
  assert.equal(res.grade, 'F');
  assert.ok(res.score <= 20);
});

test('6. warns on moderate liquidity with elevated holder concentration', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'MID / USDC',
      reserve_in_usd: '45000',
      volume_usd: { h24: '90000' },
      fdv_usd: '4500000',
      price_change_percentage: { h24: '3.1' },
      transactions: { h24: { buys: 120, sells: 110 } }
    }
  }, { mint: KNOWN_TOKENS.JUP.mint, symbol: 'MID', top10HolderPct: 52 });
  const res = evaluateTokenSafety(snap, 250);
  assert.equal(res.verdict, 'WARN');
  assert.ok(res.score >= 50 && res.score <= 75);
});

test('7. flags wash-trading turnover > 40x in evidence E4', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'WASH / SOL',
      reserve_in_usd: '150000',
      volume_usd: { h24: '9000000' },
      fdv_usd: '1000000',
      transactions: { h24: { buys: 500, sells: 500 } }
    }
  }, { mint: KNOWN_TOKENS.PYTH.mint, symbol: 'WASH', top10HolderPct: 20 });
  const res = evaluateTokenSafety(snap);
  assert.ok(res.turnoverRatio >= 60);
  assert.ok(res.evidence.some((e) => e.id === 'E4' && e.severity === 'WARN'));
});

test('8. detects momentum surge tokens (+12% & >= $250k 24h vol)', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'SURGE / USDC',
      reserve_in_usd: '800000',
      volume_usd: { h24: '1200000' },
      fdv_usd: '25000000',
      price_change_percentage: { h24: '18.4' },
      transactions: { h24: { buys: 800, sells: 400 } }
    }
  }, { mint: KNOWN_TOKENS.RAY.mint, symbol: 'SURGE', top10HolderPct: 25 });
  const res = evaluateTokenSafety(snap);
  assert.equal(res.surge, true);
});

test('9. detects heavy sell pressure > 72% sells', () => {
  const snap = normalizeGeckoPool({
    attributes: {
      name: 'DUMP / SOL',
      reserve_in_usd: '250000',
      volume_usd: { h24: '300000' },
      fdv_usd: '2000000',
      transactions: { h24: { buys: 15, sells: 85 } }
    }
  }, { mint: KNOWN_TOKENS.WIF.mint, symbol: 'DUMP', top10HolderPct: 20 });
  const res = evaluateTokenSafety(snap);
  assert.ok(res.evidence.some((e) => e.id === 'E4' && e.metric === 'orderflow'));
});

test('10. generates valid Solana Actions Blink v2.1.3 & MWA URI', () => {
  const actions = buildSolanaActions(KNOWN_TOKENS.JUP.mint, 'JUP', 100);
  assert.equal(actions.blinkAction.version, '2.1.3');
  assert.ok(actions.jupiterSwapUrl.includes(KNOWN_TOKENS.JUP.mint));
  assert.ok(actions.mwaAssociateUri.startsWith('solana-wallet://v1/associate/local'));
  assert.equal(actions.blinkAction.links.actions.length, 2);
});

test('11. live CoinGecko / GeckoTerminal Solana pool scan for SOL returns valid scored report', async () => {
  const res = await scanTokenLive('SOL', 250);
  assert.equal(res.symbol, 'SOL');
  assert.ok(res.priceUsd > 0);
  assert.ok(res.reserveUsd > 0);
  assert.ok(res.score >= 0 && res.score <= 100);
  assert.equal(res.evidence.length, 5);
});

test('12. live CoinGecko / GeckoTerminal Solana pool scan for BONK returns valid scored report', async () => {
  const res = await scanTokenLive('BONK', 100);
  assert.equal(res.symbol, 'BONK');
  assert.ok(res.priceUsd > 0);
  assert.ok(res.actions.solscanUrl.includes(KNOWN_TOKENS.BONK.mint));
});

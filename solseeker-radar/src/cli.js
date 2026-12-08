import { scanTokenLive, fetchTrendingSolanaPools, normalizeGeckoPool, evaluateTokenSafety, buildSolanaActions, resolveMint } from './radar-engine.js';

const cmd = process.argv[2] || 'check';
const arg = process.argv[3] || 'SOL';

async function main() {
  if (cmd === 'check') {
    const res = await scanTokenLive(arg, Number(process.argv[4] || 250));
    console.log(JSON.stringify(res, null, 2));
  } else if (cmd === 'trending') {
    const pools = await fetchTrendingSolanaPools();
    const scored = pools.slice(0, 5).map((p) => evaluateTokenSafety(normalizeGeckoPool(p)));
    console.log(JSON.stringify(scored.map((s) => ({ symbol: s.symbol, score: s.score, grade: s.grade, verdict: s.verdict, reserveUsd: Math.round(s.reserveUsd), priceUsd: s.priceUsd })), null, 2));
  } else if (cmd === 'blink') {
    const mint = resolveMint(arg);
    console.log(JSON.stringify(buildSolanaActions(mint, arg.toUpperCase()), null, 2));
  } else {
    console.error('Usage: node src/cli.js [check <SYMBOL|MINT> | trending | blink <SYMBOL|MINT>]');
    process.exit(1);
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exit(1);
});

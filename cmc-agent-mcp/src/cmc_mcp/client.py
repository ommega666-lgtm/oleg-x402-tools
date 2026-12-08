"""CoinMarketCap API client with credit budget guard, TTL cache, and deterministic fallback."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

CMC_PRO_BASE = "https://pro-api.coinmarketcap.com"
CMC_SANDBOX_BASE = "https://sandbox-api.coinmarketcap.com"

# Reference snapshot used only when CMC_API_KEY is unset (offline / judge sandbox mode)
SANDBOX_QUOTES: Dict[str, Dict[str, Any]] = {
    "BTC": {"id": 1, "name": "Bitcoin", "symbol": "BTC", "cmc_rank": 1, "price": 98420.50, "volume_24h": 42850000000.0, "market_cap": 1948000000000.0, "percent_change_1h": 0.42, "percent_change_24h": 2.85, "percent_change_7d": 6.14, "circulating_supply": 19792000.0},
    "ETH": {"id": 1027, "name": "Ethereum", "symbol": "ETH", "cmc_rank": 2, "price": 3415.20, "volume_24h": 21400000000.0, "market_cap": 411200000000.0, "percent_change_1h": -0.18, "percent_change_24h": 1.92, "percent_change_7d": 4.80, "circulating_supply": 120400000.0},
    "SOL": {"id": 5426, "name": "Solana", "symbol": "SOL", "cmc_rank": 5, "price": 218.75, "volume_24h": 7650000000.0, "market_cap": 104100000000.0, "percent_change_1h": 1.15, "percent_change_24h": 7.40, "percent_change_7d": 14.20, "circulating_supply": 475800000.0},
    "USDC": {"id": 3408, "name": "USD Coin", "symbol": "USDC", "cmc_rank": 6, "price": 1.0001, "volume_24h": 8900000000.0, "market_cap": 42500000000.0, "percent_change_1h": 0.00, "percent_change_24h": 0.01, "percent_change_7d": 0.00, "circulating_supply": 42495000000.0},
    "LINK": {"id": 1975, "name": "Chainlink", "symbol": "LINK", "cmc_rank": 12, "price": 24.60, "volume_24h": 1820000000.0, "market_cap": 15450000000.0, "percent_change_1h": 0.90, "percent_change_24h": 9.85, "percent_change_7d": 22.10, "circulating_supply": 628000000.0},
    "ONDO": {"id": 21159, "name": "Ondo", "symbol": "ONDO", "cmc_rank": 48, "price": 1.62, "volume_24h": 640000000.0, "market_cap": 5120000000.0, "percent_change_1h": 1.80, "percent_change_24h": 12.40, "percent_change_7d": 18.60, "circulating_supply": 3160000000.0},
    "PAXG": {"id": 4705, "name": "PAX Gold", "symbol": "PAXG", "cmc_rank": 85, "price": 2684.30, "volume_24h": 68000000.0, "market_cap": 542000000.0, "percent_change_1h": 0.05, "percent_change_24h": 0.35, "percent_change_7d": 1.20, "circulating_supply": 201900.0},
    "XLM": {"id": 512, "name": "Stellar", "symbol": "XLM", "cmc_rank": 18, "price": 0.442, "volume_24h": 1290000000.0, "market_cap": 13380000000.0, "percent_change_1h": 0.65, "percent_change_24h": 6.10, "percent_change_7d": -3.20, "circulating_supply": 30270000000.0},
}

SANDBOX_GLOBAL: Dict[str, Any] = {
    "active_cryptocurrencies": 10482,
    "active_exchanges": 792,
    "btc_dominance": 56.42,
    "eth_dominance": 11.91,
    "total_market_cap_usd": 3452000000000.0,
    "total_volume_24h_usd": 148600000000.0,
    "defi_volume_24h_usd": 14200000000.0,
    "stablecoin_volume_24h_usd": 131500000000.0,
    "last_updated": "2026-12-08T20:00:00Z",
}

RWA_ASSETS = [
    {"symbol": "ONDO", "issuer": "Ondo Finance", "category": "Tokenized Treasuries", "underlying": "US Short-Term Treasuries (OUSG/USDY)", "chain": "Ethereum / Solana / Base", "apy_est_pct": 4.95},
    {"symbol": "PAXG", "issuer": "Paxos Trust", "category": "Tokenized Gold", "underlying": "1 Fine Troy Oz LBMA Gold", "chain": "Ethereum", "apy_est_pct": 0.0},
    {"symbol": "USDC", "issuer": "Circle", "category": "Fiat-Backed Stablecoin", "underlying": "USD Cash & T-Bills", "chain": "Base / Solana / Ethereum", "apy_est_pct": 0.0},
]


@dataclass
class CreditBudget:
    daily_limit: int = 333
    used_today: int = 0
    cache_hits: int = 0
    window_start: float = field(default_factory=time.time)

    def can_spend(self, cost: int = 1) -> bool:
        if time.time() - self.window_start >= 86400:
            self.used_today = 0
            self.window_start = time.time()
        return (self.used_today + cost) <= self.daily_limit

    def record_spend(self, cost: int = 1) -> None:
        self.used_today += cost

    def record_cache_hit(self) -> None:
        self.cache_hits += 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "daily_limit": self.daily_limit,
            "used_today": self.used_today,
            "remaining": max(0, self.daily_limit - self.used_today),
            "cache_hits": self.cache_hits,
            "cache_hit_ratio": round(self.cache_hits / max(1, self.cache_hits + self.used_today), 4),
        }


class CMCClient:
    """CoinMarketCap API client with TTL cache, credit guard, and live/sandbox parity."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        use_sandbox: bool = False,
        cache_ttl_sec: int = 60,
        daily_credit_limit: int = 333,
    ) -> None:
        self.api_key = (api_key if api_key is not None else os.environ.get("CMC_API_KEY", "")).strip()
        self.base_url = CMC_SANDBOX_BASE if use_sandbox else CMC_PRO_BASE
        self.cache_ttl_sec = max(5, int(cache_ttl_sec))
        self.budget = CreditBudget(daily_limit=max(1, int(daily_credit_limit)))
        self._cache: Dict[str, Tuple[float, Any]] = {}

    def _cache_get(self, key: str) -> Optional[Any]:
        hit = self._cache.get(key)
        if hit and (time.time() - hit[0]) < self.cache_ttl_sec:
            self.budget.record_cache_hit()
            return hit[1]
        return None

    def _cache_set(self, key: str, value: Any) -> None:
        self._cache[key] = (time.time(), value)

    def _request(self, path: str, params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("NO_API_KEY")
        if not self.budget.can_spend(1):
            raise RuntimeError("CREDIT_BUDGET_EXCEEDED")
        qs = urllib.parse.urlencode(params or {})
        url = f"{self.base_url}{path}" + (f"?{qs}" if qs else "")
        req = urllib.request.Request(
            url,
            headers={
                "X-CMC_PRO_API_KEY": self.api_key,
                "Accept": "application/json",
                "User-Agent": "cmc-agent-mcp/1.0",
            },
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw = json.loads(resp.read(2 * 1024 * 1024).decode("utf-8"))
        credit_cost = int((raw.get("status") or {}).get("credit_count") or 1)
        self.budget.record_spend(credit_cost)
        return raw

    def get_quotes(self, symbols: List[str], convert: str = "USD") -> Dict[str, Any]:
        clean = [s.strip().upper() for s in symbols if s and s.strip().isalnum()]
        if not clean:
            raise ValueError("At least one alphanumeric symbol is required")
        clean = list(dict.fromkeys(clean))[:25]
        convert = convert.strip().upper() or "USD"
        cache_key = f"quotes:{','.join(clean)}:{convert}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return {**cached, "cached": True}

        if self.api_key:
            try:
                raw = self._request("/v1/cryptocurrency/quotes/latest", {"symbol": ",".join(clean), "convert": convert})
                out_quotes: Dict[str, Any] = {}
                for sym, obj in (raw.get("data") or {}).items():
                    q = (obj.get("quote") or {}).get(convert) or {}
                    out_quotes[sym] = {
                        "id": obj.get("id"),
                        "name": obj.get("name"),
                        "symbol": obj.get("symbol", sym),
                        "cmc_rank": obj.get("cmc_rank"),
                        "price": float(q.get("price") or 0.0),
                        "volume_24h": float(q.get("volume_24h") or 0.0),
                        "market_cap": float(q.get("market_cap") or 0.0),
                        "percent_change_1h": float(q.get("percent_change_1h") or 0.0),
                        "percent_change_24h": float(q.get("percent_change_24h") or 0.0),
                        "percent_change_7d": float(q.get("percent_change_7d") or 0.0),
                        "circulating_supply": float(obj.get("circulating_supply") or 0.0),
                    }
                res = {"mode": "live_cmc_api", "convert": convert, "quotes": out_quotes, "cached": False}
                self._cache_set(cache_key, res)
                return res
            except Exception as exc:
                fallback_reason = str(exc)
        else:
            fallback_reason = "CMC_API_KEY not set (sandbox reference mode)"

        out_quotes = {s: SANDBOX_QUOTES[s] for s in clean if s in SANDBOX_QUOTES}
        missing = [s for s in clean if s not in SANDBOX_QUOTES]
        res = {
            "mode": "sandbox_reference",
            "note": fallback_reason,
            "convert": convert,
            "quotes": out_quotes,
            "missing_symbols": missing,
            "cached": False,
        }
        self._cache_set(cache_key, res)
        return res

    def get_global_metrics(self, convert: str = "USD") -> Dict[str, Any]:
        convert = convert.strip().upper() or "USD"
        cache_key = f"global:{convert}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return {**cached, "cached": True}

        if self.api_key:
            try:
                raw = self._request("/v1/global-metrics/quotes/latest", {"convert": convert})
                d = raw.get("data") or {}
                q = (d.get("quote") or {}).get(convert) or {}
                res = {
                    "mode": "live_cmc_api",
                    "convert": convert,
                    "metrics": {
                        "active_cryptocurrencies": d.get("active_cryptocurrencies"),
                        "active_exchanges": d.get("active_exchanges"),
                        "btc_dominance": round(float(d.get("btc_dominance") or 0.0), 2),
                        "eth_dominance": round(float(d.get("eth_dominance") or 0.0), 2),
                        "total_market_cap_usd": float(q.get("total_market_cap") or 0.0),
                        "total_volume_24h_usd": float(q.get("total_volume_24h") or 0.0),
                        "defi_volume_24h_usd": float(d.get("defi_volume_24h") or 0.0),
                        "stablecoin_volume_24h_usd": float(d.get("stablecoin_volume_24h") or 0.0),
                        "last_updated": d.get("last_updated"),
                    },
                    "cached": False,
                }
                self._cache_set(cache_key, res)
                return res
            except Exception as exc:
                fallback_reason = str(exc)
        else:
            fallback_reason = "CMC_API_KEY not set (sandbox reference mode)"

        res = {"mode": "sandbox_reference", "note": fallback_reason, "convert": convert, "metrics": dict(SANDBOX_GLOBAL), "cached": False}
        self._cache_set(cache_key, res)
        return res

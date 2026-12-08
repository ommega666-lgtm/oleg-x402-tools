"""Agent-grade analytical engines that go beyond raw CoinMarketCap API calls."""
from __future__ import annotations

import math
from typing import Any, Dict, List


def detect_market_anomalies(quotes: Dict[str, Dict[str, Any]], min_score: float = 0.0) -> List[Dict[str, Any]]:
    """Compute multi-signal anomaly scores (turnover surge, 24h vs 7d divergence, momentum).

    Returns ranked signals with deterministic rationale so LLM agents get actionable
    intelligence rather than raw JSON dumps.
    """
    signals: List[Dict[str, Any]] = []
    for sym, q in quotes.items():
        mcap = max(1.0, float(q.get("market_cap") or 0.0))
        vol = max(0.0, float(q.get("volume_24h") or 0.0))
        c1h = float(q.get("percent_change_1h") or 0.0)
        c24h = float(q.get("percent_change_24h") or 0.0)
        c7d = float(q.get("percent_change_7d") or 0.0)

        turnover_ratio = vol / mcap
        # Expected daily pace from 7d trend vs actual 24h move
        daily_7d_pace = c7d / 7.0
        divergence = c24h - daily_7d_pace

        # Composite anomaly score (0..100)
        vol_component = min(40.0, turnover_ratio * 250.0)
        move_component = min(35.0, abs(c24h) * 2.5)
        div_component = min(25.0, abs(divergence) * 2.0)
        score = round(vol_component + move_component + div_component, 2)

        tags: List[str] = []
        if turnover_ratio >= 0.08:
            tags.append("HIGH_TURNOVER_SURGE")
        if c24h >= 5.0 and c1h > 0:
            tags.append("BULLISH_ACCELERATION")
        elif c24h <= -5.0 and c1h < 0:
            tags.append("CAPITULATION_PRESSURE")
        if c24h > 3.0 and c7d < 0:
            tags.append("REVERSAL_BREAKOUT")
        elif c24h < -3.0 and c7d > 5.0:
            tags.append("PULLBACK_IN_UPTREND")
        if not tags:
            tags.append("NORMAL_REGIME")

        if score >= min_score:
            signals.append({
                "symbol": sym,
                "name": q.get("name", sym),
                "price_usd": round(float(q.get("price") or 0.0), 6),
                "anomaly_score": score,
                "turnover_ratio_24h": round(turnover_ratio, 4),
                "change_24h_pct": round(c24h, 2),
                "change_7d_pct": round(c7d, 2),
                "pace_divergence_pct": round(divergence, 2),
                "regime_tags": tags,
            })

    signals.sort(key=lambda x: (-x["anomaly_score"], x["symbol"]))
    return signals


def evaluate_portfolio_risk(
    holdings: Dict[str, float],
    quotes: Dict[str, Dict[str, Any]],
    shock_pct: float = -20.0,
) -> Dict[str, Any]:
    """Compute portfolio valuation, Herfindahl-Hirschman concentration index (HHI),
    stablecoin buffer ratio, and drawdown stress test."""
    if not holdings:
        raise ValueError("holdings must contain at least one symbol:quantity pair")

    positions: List[Dict[str, Any]] = []
    total_usd = 0.0
    stable_usd = 0.0
    stables = {"USDC", "USDT", "DAI", "USDE", "FDUSD", "PYUSD"}

    for raw_sym, qty in holdings.items():
        sym = raw_sym.strip().upper()
        q_float = float(qty)
        if q_float < 0:
            raise ValueError(f"Negative quantity not allowed for {sym}")
        q = quotes.get(sym)
        price = float((q or {}).get("price") or 0.0)
        val = q_float * price
        total_usd += val
        if sym in stables:
            stable_usd += val
        positions.append({"symbol": sym, "quantity": q_float, "price_usd": price, "value_usd": round(val, 2)})

    hhi = 0.0
    for p in positions:
        w = (p["value_usd"] / total_usd) if total_usd > 0 else 0.0
        p["weight_pct"] = round(w * 100.0, 2)
        hhi += (w * 100.0) ** 2

    hhi = round(hhi, 1)
    if hhi >= 5000:
        concentration_grade = "HIGH_CONCENTRATION"
    elif hhi >= 2500:
        concentration_grade = "MODERATE_CONCENTRATION"
    else:
        concentration_grade = "DIVERSIFIED"

    stable_ratio = round((stable_usd / total_usd) * 100.0, 2) if total_usd > 0 else 0.0
    non_stable_usd = max(0.0, total_usd - stable_usd)
    shock_clamped = max(-95.0, min(0.0, float(shock_pct)))
    stressed_usd = round(stable_usd + non_stable_usd * (1.0 + shock_clamped / 100.0), 2)
    drawdown_usd = round(total_usd - stressed_usd, 2)

    positions.sort(key=lambda x: -x["value_usd"])
    return {
        "total_value_usd": round(total_usd, 2),
        "stablecoin_buffer_pct": stable_ratio,
        "hhi_index": hhi,
        "concentration_grade": concentration_grade,
        "stress_test": {
            "market_shock_pct": shock_clamped,
            "projected_value_usd": stressed_usd,
            "projected_drawdown_usd": drawdown_usd,
        },
        "positions": positions,
    }


def screen_rwa_assets(rwa_catalog: List[Dict[str, Any]], quotes: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Combine CoinMarketCap quotes with RWA issuer metadata & liquidity health flags."""
    rows: List[Dict[str, Any]] = []
    for item in rwa_catalog:
        sym = item["symbol"]
        q = quotes.get(sym) or {}
        mcap = float(q.get("market_cap") or 0.0)
        vol = float(q.get("volume_24h") or 0.0)
        liquidity_ratio = round(vol / max(1.0, mcap), 4)
        rows.append({
            **item,
            "price_usd": round(float(q.get("price") or 0.0), 4),
            "market_cap_usd": round(mcap, 2),
            "volume_24h_usd": round(vol, 2),
            "liquidity_ratio_24h": liquidity_ratio,
            "liquidity_grade": "DEEP" if liquidity_ratio >= 0.05 else ("MODERATE" if liquidity_ratio >= 0.01 else "THIN"),
            "change_24h_pct": round(float(q.get("percent_change_24h") or 0.0), 2),
        })
    rows.sort(key=lambda x: -x["market_cap_usd"])
    return rows

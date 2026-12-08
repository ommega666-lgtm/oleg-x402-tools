#!/usr/bin/env python3
"""JSON-RPC 2.0 Model Context Protocol (MCP) server for CoinMarketCap API (stdio + HTTP)."""
from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List

from .analytics import detect_market_anomalies, evaluate_portfolio_risk, screen_rwa_assets
from .client import CMCClient, RWA_ASSETS

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "cmc-agent-mcp", "version": "1.0.0"}

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "cmc_quote_latest",
        "description": "Fetch latest CoinMarketCap quotes (price, 24h volume, market cap, 1h/24h/7d % change) with TTL cache and credit guard.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "symbols": {"type": "array", "items": {"type": "string"}, "description": "List of ticker symbols, e.g. ['BTC','ETH','SOL']"},
                "convert": {"type": "string", "default": "USD"},
            },
            "required": ["symbols"],
        },
    },
    {
        "name": "cmc_global_metrics",
        "description": "Retrieve CoinMarketCap global crypto market metrics (total market cap, BTC/ETH dominance, DeFi & stablecoin 24h volume).",
        "inputSchema": {
            "type": "object",
            "properties": {"convert": {"type": "string", "default": "USD"}},
        },
    },
    {
        "name": "cmc_market_anomalies",
        "description": "Multi-signal market anomaly radar combining turnover surge, 24h vs 7d pace divergence, and regime tags.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "symbols": {"type": "array", "items": {"type": "string"}, "default": ["BTC", "ETH", "SOL", "LINK", "ONDO", "XLM"]},
                "min_score": {"type": "number", "default": 0.0},
            },
        },
    },
    {
        "name": "cmc_rwa_screener",
        "description": "Screen tokenized Real World Assets (ONDO, PAXG, USDC) combining CMC quotes with issuer metadata and liquidity grades.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "cmc_portfolio_risk",
        "description": "Evaluate crypto portfolio valuation, HHI concentration index, stablecoin buffer, and drawdown stress test.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "holdings": {"type": "object", "description": "Map of symbol -> quantity, e.g. {'BTC': 0.5, 'SOL': 20, 'USDC': 5000}"},
                "shock_pct": {"type": "number", "default": -20.0},
            },
            "required": ["holdings"],
        },
    },
    {
        "name": "cmc_budget_guard",
        "description": "Inspect live CMC API credit consumption, remaining daily quota, and cache hit efficiency.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


class CMCMCPServer:
    def __init__(self, client: CMCClient | None = None) -> None:
        self.client = client or CMCClient()

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        args = arguments or {}
        if name == "cmc_quote_latest":
            symbols = args.get("symbols") or ["BTC", "ETH", "SOL"]
            return self.client.get_quotes(symbols, convert=str(args.get("convert") or "USD"))
        if name == "cmc_global_metrics":
            return self.client.get_global_metrics(convert=str(args.get("convert") or "USD"))
        if name == "cmc_market_anomalies":
            symbols = args.get("symbols") or ["BTC", "ETH", "SOL", "LINK", "ONDO", "XLM"]
            q_res = self.client.get_quotes(symbols)
            signals = detect_market_anomalies(q_res["quotes"], min_score=float(args.get("min_score") or 0.0))
            return {"mode": q_res["mode"], "signals_count": len(signals), "signals": signals}
        if name == "cmc_rwa_screener":
            syms = [r["symbol"] for r in RWA_ASSETS]
            q_res = self.client.get_quotes(syms)
            rows = screen_rwa_assets(RWA_ASSETS, q_res["quotes"])
            return {"mode": q_res["mode"], "assets_count": len(rows), "assets": rows}
        if name == "cmc_portfolio_risk":
            holdings = args.get("holdings") or {}
            q_res = self.client.get_quotes(list(holdings.keys()))
            report = evaluate_portfolio_risk(holdings, q_res["quotes"], shock_pct=float(args.get("shock_pct", -20.0)))
            return {"mode": q_res["mode"], **report}
        if name == "cmc_budget_guard":
            return {"server": SERVER_INFO, "budget": self.client.budget.to_dict()}
        raise KeyError(f"Unknown tool: {name}")

    def handle_jsonrpc(self, req: Dict[str, Any]) -> Dict[str, Any]:
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        try:
            if method == "initialize":
                result = {"protocolVersion": PROTOCOL_VERSION, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                tname = str(params.get("name") or "")
                targs = params.get("arguments") or {}
                payload = self.call_tool(tname, targs)
                result = {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                    "structuredContent": payload,
                    "isError": False,
                }
            elif method == "ping":
                result = {"ok": True}
            else:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except KeyError as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}


def serve_stdio(srv: CMCMCPServer) -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        else:
            resp = srv.handle_jsonrpc(req)
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


def make_http_server(srv: CMCMCPServer, host: str = "127.0.0.1", port: int = 8799) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send(self, code: int, obj: Dict[str, Any]) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send(200, {"ok": True, "server": SERVER_INFO, "tools": len(TOOLS), "budget": srv.client.budget.to_dict()})
                return
            self._send(404, {"error": "not_found"})

        def do_POST(self) -> None:
            if self.path != "/mcp":
                self._send(404, {"error": "not_found"})
                return
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(min(length, 262144))
            try:
                req = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                self._send(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}})
                return
            self._send(200, srv.handle_jsonrpc(req))

    return ThreadingHTTPServer((host, port), Handler)


def main() -> None:
    ap = argparse.ArgumentParser(description="CMC-Agent-MCP Server (stdio or HTTP)")
    ap.add_argument("--http", action="store_true", help="Run Streamable HTTP MCP endpoint on /mcp")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8799)
    args = ap.parse_args()
    srv = CMCMCPServer()
    if args.http:
        httpd = make_http_server(srv, args.host, args.port)
        print(f"CMC-Agent-MCP HTTP listening on http://{args.host}:{args.port}/mcp", flush=True)
        httpd.serve_forever()
    else:
        serve_stdio(srv)


if __name__ == "__main__":
    main()

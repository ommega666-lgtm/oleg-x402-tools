import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cmc_mcp.analytics import detect_market_anomalies, evaluate_portfolio_risk, screen_rwa_assets
from cmc_mcp.client import CMCClient, RWA_ASSETS, SANDBOX_QUOTES
from cmc_mcp.server import CMCMCPServer, TOOLS, make_http_server


class TestCMCClientAndBudget(unittest.TestCase):
    def test_quotes_sandbox_and_ttl_cache_hit(self):
        c = CMCClient(api_key="", cache_ttl_sec=120)
        r1 = c.get_quotes(["btc", "eth", "sol"])
        self.assertEqual(r1["mode"], "sandbox_reference")
        self.assertFalse(r1["cached"])
        self.assertIn("BTC", r1["quotes"])
        r2 = c.get_quotes(["BTC", "ETH", "SOL"])
        self.assertTrue(r2["cached"])
        self.assertEqual(c.budget.cache_hits, 1)

    def test_quotes_rejects_empty_symbols(self):
        c = CMCClient(api_key="")
        with self.assertRaises(ValueError):
            c.get_quotes(["!!!", ""])

    def test_global_metrics_sandbox_and_cache(self):
        c = CMCClient(api_key="")
        g1 = c.get_global_metrics()
        self.assertGreater(g1["metrics"]["total_market_cap_usd"], 1e12)
        g2 = c.get_global_metrics()
        self.assertTrue(g2["cached"])

    def test_credit_budget_guard_enforces_limit(self):
        c = CMCClient(api_key="dummy-key", daily_credit_limit=2)
        c.budget.record_spend(2)
        self.assertFalse(c.budget.can_spend(1))
        self.assertEqual(c.budget.to_dict()["remaining"], 0)


class TestAnalytics(unittest.TestCase):
    def test_anomaly_detector_ranks_highest_signal_first(self):
        sigs = detect_market_anomalies(SANDBOX_QUOTES)
        self.assertEqual(len(sigs), len(SANDBOX_QUOTES))
        scores = [s["anomaly_score"] for s in sigs]
        self.assertEqual(scores, sorted(scores, reverse=True))
        top_syms = {s["symbol"] for s in sigs[:3]}
        self.assertTrue(top_syms & {"ONDO", "LINK", "SOL"})

    def test_anomaly_reversal_tag_detected(self):
        sigs = {s["symbol"]: s for s in detect_market_anomalies(SANDBOX_QUOTES)}
        self.assertIn("REVERSAL_BREAKOUT", sigs["XLM"]["regime_tags"])

    def test_portfolio_risk_hhi_and_stress_test(self):
        rep = evaluate_portfolio_risk({"BTC": 0.1, "USDC": 5000}, SANDBOX_QUOTES, shock_pct=-30.0)
        self.assertAlmostEqual(rep["total_value_usd"], 9842.05 + 5000.50, places=1)
        self.assertGreater(rep["stablecoin_buffer_pct"], 30.0)
        self.assertGreater(rep["hhi_index"], 5000.0)
        self.assertEqual(rep["concentration_grade"], "HIGH_CONCENTRATION")
        self.assertLess(rep["stress_test"]["projected_value_usd"], rep["total_value_usd"])

    def test_portfolio_rejects_negative_quantity(self):
        with self.assertRaises(ValueError):
            evaluate_portfolio_risk({"BTC": -1}, SANDBOX_QUOTES)

    def test_rwa_screener_returns_sorted_assets_with_grades(self):
        rows = screen_rwa_assets(RWA_ASSETS, SANDBOX_QUOTES)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["symbol"], "USDC")
        self.assertIn(rows[1]["liquidity_grade"], ("DEEP", "MODERATE", "THIN"))


class TestMCPProtocolAndHTTP(unittest.TestCase):
    def setUp(self):
        self.srv = CMCMCPServer(CMCClient(api_key=""))

    def test_initialize_and_tools_list(self):
        r_init = self.srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(r_init["result"]["serverInfo"]["name"], "cmc-agent-mcp")
        r_list = self.srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(len(r_list["result"]["tools"]), len(TOOLS))

    def test_all_six_tools_via_jsonrpc(self):
        calls = [
            ("cmc_quote_latest", {"symbols": ["BTC", "SOL"]}),
            ("cmc_global_metrics", {}),
            ("cmc_market_anomalies", {"min_score": 10}),
            ("cmc_rwa_screener", {}),
            ("cmc_portfolio_risk", {"holdings": {"BTC": 0.5, "ETH": 2, "USDC": 10000}}),
            ("cmc_budget_guard", {}),
        ]
        for idx, (tname, targs) in enumerate(calls, start=10):
            resp = self.srv.handle_jsonrpc({
                "jsonrpc": "2.0", "id": idx, "method": "tools/call",
                "params": {"name": tname, "arguments": targs},
            })
            self.assertNotIn("error", resp, f"Tool {tname} returned error: {resp}")
            self.assertFalse(resp["result"]["isError"])
            self.assertIsInstance(resp["result"]["structuredContent"], dict)

    def test_unknown_tool_and_unknown_method(self):
        r1 = self.srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {"name": "no_such_tool"}})
        self.assertEqual(r1["error"]["code"], -32602)
        r2 = self.srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 100, "method": "invalid/method"})
        self.assertEqual(r2["error"]["code"], -32601)

    def test_http_mcp_and_health_endpoints(self):
        httpd = make_http_server(self.srv, "127.0.0.1", 0)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
                self.assertEqual(r.status, 200)
                h = json.loads(r.read().decode())
                self.assertTrue(h["ok"])
                self.assertEqual(h["tools"], 6)

            payload = json.dumps({
                "jsonrpc": "2.0", "id": 7, "method": "tools/call",
                "params": {"name": "cmc_market_anomalies", "arguments": {"symbols": ["BTC", "SOL", "ONDO"]}},
            }).encode()
            req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=5) as r:
                self.assertEqual(r.status, 200)
                d = json.loads(r.read().decode())
                self.assertEqual(d["result"]["structuredContent"]["signals_count"], 3)
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()

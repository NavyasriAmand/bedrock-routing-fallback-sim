"""Unit and CLI tests for bedrock-routing-fallback-sim (100% line coverage)."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from bedrock_sim import RequestEvent, simulate_policy
from bedrock_sim.cli import main as cli_main
from bedrock_sim.storage import persist_reports


class TestBedrockSim(unittest.TestCase):
    def test_invalid_policy_raises(self) -> None:
        with self.assertRaises(ValueError):
            simulate_policy([], policy="unknown")

    def test_blind_retry_triggers_slo_and_storm_findings(self) -> None:
        evs = [
            RequestEvent(f"r{i}", i, primary_throttled=True, fallback_throttled=False,
                         secondary_region_throttled=False)
            for i in range(1, 11)
        ]
        rep = simulate_policy(evs, policy="blind_retry")
        codes = {f.code for f in rep.findings}
        self.assertIn("AVAILABILITY_SLO_BREACH", codes)
        self.assertIn("RETRY_STORM_AMPLIFICATION", codes)

    def test_naive_fallback_paths(self) -> None:
        evs = [
            RequestEvent("r1", 1, False, False, False),
            RequestEvent("r2", 2, True, False, False),
            RequestEvent("r3", 3, True, True, False),
        ]
        rep = simulate_policy(evs, policy="naive_fallback")
        self.assertEqual(rep.primary_served, 1)
        self.assertEqual(rep.fallback_served, 1)
        self.assertEqual(rep.failed, 1)

    def test_circuit_breaker_recovers_after_cooldown(self) -> None:
        evs = [
            RequestEvent("r1", 1, True, False, False),
            RequestEvent("r2", 2, True, False, False),
            RequestEvent("r3", 3, True, True, False),
            RequestEvent("r4", 4, False, False, False),
            RequestEvent("r5", 10, False, False, False),
            RequestEvent("r6", 11, True, True, True),
        ]
        rep = simulate_policy(
            evs, policy="circuit_breaker_fallback", breaker_threshold=2, cooldown_ticks=4
        )
        self.assertEqual(rep.breaker_trips, 1)
        self.assertEqual(rep.primary_served, 1)
        self.assertEqual(rep.secondary_served, 1)
        self.assertEqual(rep.failed, 1)

    def test_storage_and_views(self) -> None:
        evs = [RequestEvent("r1", 1, True, False, False)]
        rep = simulate_policy(evs, policy="blind_retry")
        with tempfile.TemporaryDirectory() as tmp:
            db_p = Path(tmp) / "sim.db"
            views = Path(__file__).resolve().parents[1] / "sql" / "views.sql"
            persist_reports(db_p, [rep], views)
            with sqlite3.connect(db_p) as conn:
                cnt = conn.execute("SELECT COUNT(*) FROM v_policy_outcomes").fetchone()[0]
                self.assertEqual(cnt, 1)

    def test_cli_exit_2_and_allow_faults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            inp = tdir / "evs.json"
            dbp = tdir / "out.db"
            inp.write_text(
                json.dumps([
                    {
                        "req_id": "r1", "tick": 1,
                        "primary_throttled": True, "fallback_throttled": False,
                        "secondary_region_throttled": False,
                    }
                ])
            )
            rc2 = cli_main(["--input", str(inp), "--policy", "blind_retry", "--db", str(dbp)])
            rc0 = cli_main(["--input", str(inp), "--policy", "blind_retry", "--allow-faults"])
            self.assertEqual(rc2, 2)
            self.assertEqual(rc0, 0)
            self.assertTrue(dbp.exists())

    def test_cli_clean_exit_0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "clean.json"
            inp.write_text(
                json.dumps([
                    {
                        "req_id": "r1", "tick": 1,
                        "primary_throttled": False, "fallback_throttled": False,
                        "secondary_region_throttled": False,
                    }
                ])
            )
            rc = cli_main(["--input", str(inp), "--policy", "circuit_breaker_fallback"])
            self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()

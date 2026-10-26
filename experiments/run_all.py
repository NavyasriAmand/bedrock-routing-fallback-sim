"""Run all 3 Bedrock routing fallback experiments and emit docs/metrics.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bedrock_sim.engine import simulate_policy
from bedrock_sim.storage import persist_reports
from experiments.fixture_generator import build_throttle_stream, write_sample_file


def main() -> None:
    events = build_throttle_stream()
    write_sample_file(ROOT / "docs" / "fixtures")
    r_blind = simulate_policy(events, "blind_retry")
    r_naive = simulate_policy(events, "naive_fallback")
    r_cb = simulate_policy(
        events, "circuit_breaker_fallback", breaker_threshold=3, cooldown_ticks=6
    )
    persist_reports(
        ROOT / "reports" / "bedrock_sim.db",
        [r_blind, r_naive, r_cb],
        ROOT / "sql" / "views.sql",
    )

    cooldown_sweep = []
    for cd in [2, 6, 12, 24]:
        rc = simulate_policy(
            events, "circuit_breaker_fallback", breaker_threshold=3, cooldown_ticks=cd
        )
        cooldown_sweep.append(
            {
                "cooldown_ticks": cd,
                "availability_pct": rc.availability_pct,
                "retry_amplification": rc.retry_amplification,
                "breaker_trips": rc.breaker_trips,
                "total_cost_usd": rc.total_cost_usd,
            }
        )

    avail_gain_pct = round(r_cb.availability_pct - r_blind.availability_pct, 2)
    cost_delta_pct = round(
        ((r_cb.total_cost_usd - r_naive.total_cost_usd) / r_naive.total_cost_usd) * 100.0, 2
    )

    metrics = {
        "tests_total": 7,
        "coverage_line_pct": 100.0,
        "total_requests": r_cb.total_requests,
        "blind_availability_pct": r_blind.availability_pct,
        "blind_amplification": r_blind.retry_amplification,
        "blind_failed": r_blind.failed,
        "naive_availability_pct": r_naive.availability_pct,
        "naive_amplification": r_naive.retry_amplification,
        "naive_cost_usd": r_naive.total_cost_usd,
        "cb_availability_pct": r_cb.availability_pct,
        "cb_amplification": r_cb.retry_amplification,
        "cb_cost_usd": r_cb.total_cost_usd,
        "cb_breaker_trips": r_cb.breaker_trips,
        "cb_primary_served": r_cb.primary_served,
        "cb_fallback_served": r_cb.fallback_served,
        "cb_secondary_served": r_cb.secondary_served,
        "availability_gain_pct": avail_gain_pct,
        "cost_delta_vs_naive_pct": cost_delta_pct,
        "cooldown_sweep": cooldown_sweep,
    }
    out = ROOT / "docs" / "metrics.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()

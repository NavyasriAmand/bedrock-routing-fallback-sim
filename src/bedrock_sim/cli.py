"""CLI gate for AWS Bedrock multi-model routing resilience checks."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from bedrock_sim.engine import RequestEvent, simulate_policy
from bedrock_sim.storage import persist_reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bedrock routing & fallback resilience gate")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--policy", default="blind_retry")
    parser.add_argument("--slo", type=float, default=99.0)
    parser.add_argument("--db", type=Path, default=None)
    parser.add_argument("--allow-faults", action="store_true")
    args = parser.parse_args(argv)

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    events = [RequestEvent(**r) for r in raw]
    rep = simulate_policy(events, policy=args.policy, slo_availability_pct=args.slo)
    if args.db is not None:
        views = Path(__file__).resolve().parents[2] / "sql" / "views.sql"
        persist_reports(args.db, [rep], views)

    summary = {
        "policy": rep.policy_name,
        "total_requests": rep.total_requests,
        "availability_pct": rep.availability_pct,
        "retry_amplification": rep.retry_amplification,
        "total_cost_usd": rep.total_cost_usd,
        "breaker_trips": rep.breaker_trips,
        "findings": len(rep.findings),
    }
    print(json.dumps(summary, indent=2))
    if rep.findings and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

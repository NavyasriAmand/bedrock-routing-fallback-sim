"""Verify every metric in docs/metrics.json appears verbatim in README.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    keys = [
        "tests_total",
        "coverage_line_pct",
        "total_requests",
        "blind_availability_pct",
        "blind_amplification",
        "blind_failed",
        "naive_availability_pct",
        "naive_amplification",
        "cb_availability_pct",
        "cb_amplification",
        "cb_cost_usd",
        "cb_breaker_trips",
        "availability_gain_pct",
    ]
    missing: list[str] = []
    for k in keys:
        val = metrics[k]
        cands = [str(val)]
        if isinstance(val, float):
            cands.extend([f"{val:.2f}", f"{val:.1f}"])
        if not any(c in readme for c in cands):
            missing.append(f"{k}={val}")
    if missing:
        print("README metric drift detected:", ", ".join(missing))
        return 1
    print(f"README receipts verified: all {len(keys)} metrics matched.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

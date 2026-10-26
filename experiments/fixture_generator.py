"""Deterministic 300-request Bedrock throttling burst fixture generator."""
from __future__ import annotations

import json
from pathlib import Path

from bedrock_sim.engine import RequestEvent


def build_throttle_stream() -> list[RequestEvent]:
    """Build 300 requests across 2 regional 429 burst windows and a brief dual-throttle overlap."""
    events: list[RequestEvent] = []
    for tick in range(1, 301):
        # Burst 1: ticks 40..99 primary throttled; ticks 65..74 fallback also throttled
        # Burst 2: ticks 180..229 primary throttled; ticks 200..209 fallback also throttled
        p_th = (40 <= tick <= 99) or (180 <= tick <= 229)
        f_th = (65 <= tick <= 74) or (200 <= tick <= 209)
        # Secondary region healthy except 1 isolated tick (tick 205)
        s_th = tick == 205
        events.append(
            RequestEvent(
                req_id=f"req-{tick:04d}",
                tick=tick,
                primary_throttled=p_th,
                fallback_throttled=f_th,
                secondary_region_throttled=s_th,
            )
        )
    return events


def write_sample_file(out_dir: Path) -> None:
    events = build_throttle_stream()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "throttle_stream.json").write_text(
        json.dumps([e.__dict__ for e in events], indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    write_sample_file(Path("docs/fixtures"))

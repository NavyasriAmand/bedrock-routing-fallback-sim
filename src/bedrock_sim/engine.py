"""Deterministic Bedrock throttling, circuit breaker, and cross-region fallback engine."""
from __future__ import annotations

from dataclasses import dataclass

ENDPOINT_COST_USD: dict[str, float] = {
    "sonnet-us-east-1": 0.0180,
    "haiku-us-east-1": 0.0032,
    "sonnet-us-west-2": 0.0185,
}


@dataclass(frozen=True)
class RequestEvent:
    req_id: str
    tick: int
    primary_throttled: bool
    fallback_throttled: bool
    secondary_region_throttled: bool


@dataclass(frozen=True)
class RoutingTrace:
    req_id: str
    policy_name: str
    served_by: str
    status: str
    attempts: int
    cost_usd: float


@dataclass(frozen=True)
class RoutingFinding:
    code: str
    policy_name: str
    detail: str


@dataclass(frozen=True)
class RoutingReport:
    policy_name: str
    total_requests: int
    succeeded: int
    failed: int
    availability_pct: float
    primary_served: int
    fallback_served: int
    secondary_served: int
    total_attempts: int
    retry_amplification: float
    total_cost_usd: float
    breaker_trips: int
    traces: list[RoutingTrace]
    findings: list[RoutingFinding]


def simulate_policy(
    events: list[RequestEvent],
    policy: str = "circuit_breaker_fallback",
    breaker_threshold: int = 3,
    cooldown_ticks: int = 6,
    slo_availability_pct: float = 99.0,
) -> RoutingReport:
    """Simulate request routing under blind_retry, naive_fallback, or circuit_breaker_fallback."""
    if policy not in ("blind_retry", "naive_fallback", "circuit_breaker_fallback"):
        raise ValueError(f"Unsupported policy: {policy}")

    traces: list[RoutingTrace] = []
    findings: list[RoutingFinding] = []
    succeeded = failed = primary_s = fallback_s = secondary_s = 0
    total_attempts = breaker_trips = 0
    total_cost = 0.0

    consec_fail = 0
    breaker_open_until = -1

    for ev in events:
        attempts = 0
        served = "NONE"
        status = "FAILED"
        cost = 0.0

        if policy == "blind_retry":
            attempts = 3 if ev.primary_throttled else 1
            if not ev.primary_throttled:
                served = "sonnet-us-east-1"
                status = "OK"
                cost = ENDPOINT_COST_USD[served]
        elif policy == "naive_fallback":
            attempts = 1
            if not ev.primary_throttled:
                served = "sonnet-us-east-1"
                status = "OK"
                cost = ENDPOINT_COST_USD[served]
            else:
                attempts += 1
                if not ev.fallback_throttled:
                    served = "haiku-us-east-1"
                    status = "OK"
                    cost = ENDPOINT_COST_USD[served]
        else:
            breaker_active = ev.tick <= breaker_open_until
            if not breaker_active:
                attempts += 1
                if not ev.primary_throttled:
                    served = "sonnet-us-east-1"
                    status = "OK"
                    cost = ENDPOINT_COST_USD[served]
                    # Bug in v0.1.0: forgets to reset consec_fail = 0 on primary recovery
                else:
                    consec_fail += 1
                    if consec_fail >= breaker_threshold:
                        breaker_open_until = ev.tick + cooldown_ticks
                        breaker_trips += 1
            if status != "OK":
                attempts += 1
                if not ev.fallback_throttled:
                    served = "haiku-us-east-1"
                    status = "OK"
                    cost = ENDPOINT_COST_USD[served]
                else:
                    attempts += 1
                    if not ev.secondary_region_throttled:
                        served = "sonnet-us-west-2"
                        status = "OK"
                        cost = ENDPOINT_COST_USD[served]

        total_attempts += attempts
        total_cost += cost
        if status == "OK":
            succeeded += 1
            if served == "sonnet-us-east-1":
                primary_s += 1
            elif served == "haiku-us-east-1":
                fallback_s += 1
            else:
                secondary_s += 1
        else:
            failed += 1
        traces.append(RoutingTrace(ev.req_id, policy, served, status, attempts, cost))

    n = len(events) or 1
    avail = round((succeeded / n) * 100.0, 2)
    amp = round(total_attempts / n, 3)

    if avail < slo_availability_pct:
        findings.append(
            RoutingFinding(
                "AVAILABILITY_SLO_BREACH",
                policy,
                f"Availability {avail:.2f}% fell below {slo_availability_pct:.2f}% SLO",
            )
        )
    if amp > 1.35:
        findings.append(
            RoutingFinding(
                "RETRY_STORM_AMPLIFICATION",
                policy,
                f"Retry amplification {amp:.3f}x exceeded 1.35x stability cap",
            )
        )

    return RoutingReport(
        policy_name=policy,
        total_requests=len(events),
        succeeded=succeeded,
        failed=failed,
        availability_pct=avail,
        primary_served=primary_s,
        fallback_served=fallback_s,
        secondary_served=secondary_s,
        total_attempts=total_attempts,
        retry_amplification=amp,
        total_cost_usd=round(total_cost, 4),
        breaker_trips=breaker_trips,
        traces=traces,
        findings=findings,
    )

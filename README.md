![bedrock-routing-fallback-sim](docs/banner.svg)

# bedrock-routing-fallback-sim

[![CI](https://github.com/NavyasriAmand/bedrock-routing-fallback-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/bedrock-routing-fallback-sim/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3B2A40)
![Zero Dependencies](https://img.shields.io/badge/runtime_deps-0-D1C9DE)
![Coverage](https://img.shields.io/badge/coverage-100.0%25-E5879C)

Deterministic AWS Bedrock multi-model routing, stateful circuit-breaker, and cross-region throttling fallback simulator backed by SQLite outcome views.

## The Structural Impossibility

Enterprise GenAI applications running on Amazon Bedrock routinely rely on SDK default blind retries against a single regional model endpoint (`sonnet-us-east-1`). During sustained 429 throttling bursts, blind retries structurally amplify outbound traffic into a retry storm while still dropping every throttled request, collapsing end-to-end availability far below a 99.0% enterprise SLO.

## The Uncomfortable Numbers

Measured across `300` deterministic requests spanning two regional 429 throttling bursts and dual-model throttle overlaps (`docs/metrics.json`):

| Metric | Measured Value |
| :--- | :--- |
| Simulated Inference Requests | `300` |
| Blind Retry Availability & Failed Requests | `63.33%` (`110` failed) |
| Blind Retry Amplification | `1.733x` |
| Naive Local Fallback Availability & Amplification | `93.33%` (`1.367x`) |
| Circuit Breaker + Cross-Region Availability | `99.67%` (`+36.34%` gain) |
| Circuit Breaker Retry Amplification & Trips | `1.133x` (`16` breaker trips) |
| Circuit Breaker Total Cost | `$3.9707` USD |
| Test Suite & Line Coverage | `7` tests, `100.0%` line coverage |

## Quickstart

```bash
git clone https://github.com/NavyasriAmand/bedrock-routing-fallback-sim.git
cd bedrock-routing-fallback-sim
make verify
```

Run the resilience gate CLI against the 300-request throttling stream (exits `2` on `blind_retry` SLO breach / retry storm; `0` on `circuit_breaker_fallback` or `--allow-faults`):

```bash
PYTHONPATH=src python3 -m bedrock_sim.cli \
  --input docs/fixtures/throttle_stream.json \
  --policy blind_retry \
  --db reports/bedrock_sim.db
```

## Claim 1: Circuit Breaking + Cross-Region Failover Recovers 99.67% Availability

Comparing all three routing policies on the identical 300-request burst stream shows why local fast fallback (`haiku-us-east-1`) alone still breaches a 99.0% SLO during correlated regional throttling (`93.33%`), whereas adding a stateful circuit breaker and `us-west-2` overflow lifts availability to `99.67%`:

| Routing Policy | Availability | Retry Amplification | Total Cost (USD) |
| :--- | :--- | :--- | :--- |
| `blind_retry` | `63.33%` | `1.733x` | `$3.4200` |
| `naive_fallback` | `93.33%` | `1.367x` | `$3.7080` |
| `circuit_breaker_fallback` | `99.67%` | `1.133x` | `$3.9707` |

## Claim 2: Traffic Distribution Balances Cost and Resilience

Under `circuit_breaker_fallback`, `184` requests complete on primary `sonnet-us-east-1`, `96` overflow cheaply onto `haiku-us-east-1`, and `19` fail over to `sonnet-us-west-2` during correlated dual-throttling ticks.

## Claim 3: Cooldown Window Tuning Controls Retry Amplification vs. Primary Recovery

Sweeping `cooldown_ticks` from `2` to `24` quantifies the trade-off between faster primary probing and lower retry amplification:

| Cooldown Window | Availability | Retry Amplification | Breaker Trips | Total Cost |
| :--- | :--- | :--- | :--- | :--- |
| `2 ticks` | `99.67%` | `1.200x` | `36` | `$4.03` |
| `6 ticks` | `99.67%` | `1.133x` | `16` | `$3.97` |
| `12 ticks` | `99.67%` | `1.110x` | `9` | `$3.90` |
| `24 ticks` | `99.67%` | `1.097x` | `5` | `$3.78` |

## The Bug the Measurement Found

In `v0.1.0`, `simulate_policy()` failed to reset `consec_fail = 0` after a successful `sonnet-us-east-1` completion. Once the breaker tripped during Burst 1, any single isolated 429 after cooldown immediately re-tripped the circuit breaker instead of requiring 3 fresh consecutive failures. Resetting `consec_fail = 0` on primary success fixed the sticky-breaker defect and is permanently verified by `test_circuit_breaker_recovers_after_cooldown`.

## Architecture

![Architecture](docs/architecture.svg)

Throttling streams enter `simulate_policy()` (`engine.py`), which models per-tick endpoint availability, circuit-breaker state transitions, and cost per completed call before persisting full traces and findings to SQLite (`storage.py`).

### SQLite Audit Views (`sql/views.sql`)

```sql
-- Compare policy availability, failures, and total USD spend
SELECT policy_name, total_requests, succeeded, failed, total_cost_usd
FROM v_policy_outcomes;

-- Inspect endpoint traffic mix per routing policy
SELECT policy_name, served_by, request_count
FROM v_endpoint_mix;
```

## Evidence & Interactive Explorer

![Bedrock Routing Overview](docs/evidence/bedrock_routing_overview.png)

Open the interactive glassmorphic Resilience Explorer on GitHub Pages (`index.html` and `docs/index.html`) to drag live 429 throttle-rate sliders with real-time comparison bars, toggle cross-region failover, expand inline ADRs, switch Light/Dark glass modes, and copy the CLI command in one click.

## What This Cannot Measure

- **Output quality variance between Sonnet and Haiku**: Fallback to `haiku-us-east-1` preserves availability and cuts cost, but task-specific quality degradation should be gated separately with an offline eval suite.
- **Network RTT jitter**: Deterministic tick simulation models attempt amplification rather than wall-clock millisecond network variance.
- **Token-per-minute (TPM) quota refill curves**: Throttling is modeled as deterministic burst windows rather than live AWS token-bucket refill telemetry.

## Layout, Exit Codes, and Reproduction

```text
src/bedrock_sim/       Routing policies, circuit breaker, SQLite storage, CLI gate
experiments/           Deterministic 300-tick throttling stream and 3-experiment runner
sql/views.sql          SQLite policy outcomes, endpoint mix, and SLO findings views
tests/                 7 unit and CLI tests (100.0% line coverage)
tools/                 Hygiene, lint, coverage, receipt verification, Pages builder
docs/adr/              3 Architecture Decision Records (ADR-001 through ADR-003)
```

- Exit `0`: Policy clears the 99.0% availability SLO and 1.35x retry-amplification cap (or `--allow-faults`).
- Exit `2`: `AVAILABILITY_SLO_BREACH` or `RETRY_STORM_AMPLIFICATION` detected.

### Full Reproduction Commands

```bash
make experiments   # Re-run all 3 routing policies and refresh docs/metrics.json
make evidence      # Regenerate evidence chart and glassmorphic social preview
make pages         # Rebuild dual interactive glassmorphic GitHub Pages (/ and docs/)
make verify        # Run hygiene, lint, 100% coverage tests, and README receipt check
```

## Tech Stack & Architecture Decisions

- **Python 3.12 stdlib + SQLite**: Zero third-party runtime dependencies for deterministic CI execution across Linux, macOS, and Windows (`verify.bat`).
- **ADRs**: See [ADR-001](docs/adr/ADR-001-circuit-breaker-over-blind-retry.md), [ADR-002](docs/adr/ADR-002-reset-consecutive-failures-on-recovery.md), and [ADR-003](docs/adr/ADR-003-cross-region-secondary-overflow.md).

## The Pivot & Future Work

Next iterations can ingest CloudWatch `ThrottlingException` logs directly from AWS Bedrock production invocations, add adaptive EWMA latency routing, and pair cross-region fallback with quality-tier guardrails.

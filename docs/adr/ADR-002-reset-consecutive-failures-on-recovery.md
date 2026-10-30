# ADR-002: Reset Consecutive Failure Counter Upon Primary Recovery

## Status
Accepted

## Context
In `v0.1.0`, failing to reset `consec_fail = 0` after a successful primary call left the breaker primed to trip permanently on any single transient 429 later in the window.

## Decision
Reset `consec_fail = 0` immediately on every successful `sonnet-us-east-1` completion, guarded by `test_circuit_breaker_recovers_after_cooldown`.

## Consequences
Traffic returns cleanly to the primary model after cooldown without sticky fallback lock-in.

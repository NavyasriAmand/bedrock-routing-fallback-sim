# ADR-001: Replace Blind Exponential Retries With a Stateful Circuit Breaker

## Status
Accepted

## Context
Under sustained AWS Bedrock 429 throttling bursts, blind retries amplify outbound request volume by 1.7x+ while still failing every throttled request.

## Decision
Trip a stateful circuit breaker after 3 consecutive primary failures and bypass the primary endpoint during a deterministic cooldown window.

## Consequences
Cuts retry amplification near 1.0x while preserving throughput via fast fallback endpoints.

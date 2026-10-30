# ADR-003: Add Cross-Region Secondary Overflow Behind Local Fast Fallback

## Status
Accepted

## Context
During correlated regional capacity events, both primary (`sonnet-us-east-1`) and local fallback (`haiku-us-east-1`) can throttle simultaneously.

## Decision
Chain `sonnet-us-east-1 -> haiku-us-east-1 -> sonnet-us-west-2` so local fast fallback handles cost-efficient overflow while cross-region secondary absorbs correlated outages.

## Consequences
Lifts availability above the 99.0% SLO even during dual-model throttling overlaps.

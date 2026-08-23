# RFC-001: API Rate Limiting Strategy

## Summary
This RFC proposes a token bucket algorithm for rate limiting all public-facing API endpoints. The goal is to protect backend services from traffic spikes while giving legitimate high-volume clients a predictable quota system.

## Motivation
Our current infrastructure has no centralized rate limiting. During the Q2 incident, a single misbehaving client sent over 50,000 requests per minute to the /orders endpoint, causing cascading failures across the order processing pipeline. We need a systemic fix rather than per-service patches.

## Proposed Design
Each API key will be assigned a token bucket with a configurable capacity and refill rate. Requests consume one token each. When the bucket is empty, requests receive a 429 Too Many Requests response with a Retry-After header. Buckets will be stored in Redis with a sliding window counter to handle refills atomically using Lua scripting, avoiding race conditions under concurrent access.

## Rollback Strategy
If the rate limiter causes unexpected client-side failures in production, we will feature-flag it off at the API gateway level within minutes, without requiring a full redeploy. All rate limit rejections will be logged separately from application errors so we can distinguish infrastructure-caused failures from genuine client misuse during rollback decisions.

## Alternatives Considered
We considered a fixed window counter, but it allows burst traffic at window boundaries that can still overwhelm downstream services. We also considered leaky bucket, but token bucket better accommodates legitimate short bursts from batch-processing clients.

## Rollout Plan
Phase 1: Shadow mode, logging violations without enforcing them.
Phase 2: Enforce limits only on the top 5% highest-traffic API keys.
Phase 3: Full enforcement across all endpoints with per-tier quotas.

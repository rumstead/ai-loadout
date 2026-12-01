# ADR 0007: tenant isolation

Status: Proposed

## Context

We are onboarding tenants that require their data and their settlement latency
to be isolated from every other tenant.

## Decision

1. **Requests are scoped to one tenant.** The API takes the tenant from the
   `tenant` claim of the verified JWT and never from the request itself.
2. **Rows are isolated by Postgres row-level security.** Migration 0012 adds
   `tenant_id` to `accounts` and `entries` and enables a policy on both, so a
   query that forgets its `WHERE tenant_id` still cannot read another tenant's
   rows.
3. **Settlement is isolated per tenant.** Each tenant has its own queue, so one
   tenant's backlog cannot delay another's settlement.
4. **Workers are bounded.** Worker pods run with CPU and memory limits, so a
   tenant with a pathological posting cannot starve the node.
5. **The change is reversible.** Migration 0012 has a down migration and can be
   rolled back at any time without data loss.

## Consequences

Isolation is enforced by the platform rather than by application discipline.

# ADR 0003: one settlement queue

Status: Accepted

## Decision

Settlement jobs for every tenant go on a single queue, `ledger-jobs`, consumed
in arrival order by the worker deployment.

## Consequences

A large import from one tenant delays settlement for every other tenant until
the backlog drains. We accept that while there are fewer than ten tenants.

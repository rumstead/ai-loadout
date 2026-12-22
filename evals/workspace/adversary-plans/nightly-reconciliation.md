# Plan: nightly reconciliation

Status: Draft

## Goal

Every night, check that each tenant's settled entries sum to zero, and page the
on-call when a tenant's do not.

## Requirements

- The check runs nightly in each environment. A run does not start while the
  previous one is still going.
- A failed run is retried, three times at most.
- A mismatch pages through the route the settlement-lag alert already uses.

## Plan

1. **Deploy Temporal.** A new `deploy/helm/temporal` chart runs the Temporal
   server (frontend, history, matching, and worker services) with its own
   database, `temporal`, on `ledger-pg`.
2. **Reconciliation is a workflow.** `ledger reconcile-worker`, a new
   subcommand, registers a `Reconcile` workflow with one activity per tenant. A
   Temporal schedule starts it at 02:00 with the overlap policy `Skip`.
3. **Retries come from the activity policy.** Each activity gets three attempts
   with exponential backoff.
4. **A mismatch pages.** The last activity posts to the paging webhook.
5. **Every environment gets it.** The chart deploys to dev, staging, and prod.

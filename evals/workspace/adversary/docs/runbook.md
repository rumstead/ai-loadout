# Runbook

## Deploy

`helm upgrade ledger deploy/helm/ledger -f values-<env>.yaml`. The release job
applies pending migrations before the new pods start.

## Rollback

`helm rollback ledger`, then run the down migration for anything the release
applied.

## Paging

Settlement lag over five minutes pages the on-call.

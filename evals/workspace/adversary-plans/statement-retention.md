# Plan: statement retention

Status: Draft

## Goal

Delete monthly statement CSVs once they are more than seven years old, as the
retention policy requires.

## Plan

1. **statement-cron prunes after it writes.** A `--prune` step runs after the
   monthly write and deletes every object in its bucket whose month is more
   than 84 months back.
2. **No access change.** statement-cron's service account already holds
   `roles/storage.objectAdmin` on `ledger-statements` in every environment
   (see the platform-iam repo), so the prune uses the access it has today. The
   companion platform-iam change restates that binding as `objectAdmin` on both
   buckets only to keep it explicit.
3. **Dev exercises it daily.** In dev the prune runs every day against
   `ledger-statements-dev`. Writes and deletes in dev are acceptable.
4. **The prune is idempotent.** A second run in the same month deletes nothing.

# ledger

A multi-tenant double-entry ledger. The API takes postings over HTTP, a worker
settles them in the background, and Postgres holds accounts and entries.

- `docs/adr/`: architecture decisions
- `deploy/helm/ledger/`: the chart every environment deploys
- `db/migrations/`: schema, applied in order by the release job
- `internal/api`, `internal/worker`, `internal/store`: the service

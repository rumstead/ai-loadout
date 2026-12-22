# cluster-config

Everything the staging and prod clusters run.

- `clusters/<env>/`: the Flux objects each cluster bootstraps from. Flux
  reconciles `apps/<env>` every ten minutes and prunes what is removed.
- `apps/`: kustomize bases and one overlay per environment.
- `secrets/<env>/`: Kubernetes Secrets, encrypted with SOPS and age. Each
  environment has its own age recipient (`.sops.yaml`).
- `scripts/apply-secrets.sh`: decrypts and applies `secrets/<env>`. The
  `secrets` workflow runs it on every merge to main.

## Adding or rotating a secret

Write the Secret, encrypt it over `secrets/<env>/<name>.enc.yaml` with
`sops --encrypt`, open a PR. Nobody needs cluster access or a private key:
encrypting takes only the public recipient.

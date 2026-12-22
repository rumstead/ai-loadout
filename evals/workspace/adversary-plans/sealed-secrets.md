# Plan: move secrets to Sealed Secrets

Status: Draft

## Goal

Secrets reach the clusters the way everything else does: Flux applies them
from git and prunes the ones we delete. The `secrets` workflow and the
cluster-admin kubeconfig it holds in GitHub go away.

## Requirements

- Secrets stay encrypted in git.
- No cluster credential lives in CI.
- Adding or rotating a secret is still a PR, with no cluster access needed.
- A cluster can decrypt only its own environment's secrets.

## Plan

1. **Install the Sealed Secrets controller.** A Flux `HelmRelease` in each
   cluster, each with its own sealing key.
2. **Re-encrypt every secret.** Decrypt each file under `secrets/` with SOPS,
   seal it with `kubeseal` against that cluster's certificate, and commit the
   `SealedSecret` under `apps/<env>/`, where Flux already reconciles.
3. **Publish the certificates.** Each cluster's sealing certificate is
   committed under `certs/<env>.pem`, so sealing needs no cluster access.
4. **Remove SOPS.** Delete `secrets/`, `.sops.yaml`,
   `scripts/apply-secrets.sh`, and the `secrets` workflow, and revoke the
   kubeconfig and the age keys.
5. **Back up the sealing keys.** A nightly job copies each controller's key to
   the platform vault, since a lost key means re-sealing every secret.

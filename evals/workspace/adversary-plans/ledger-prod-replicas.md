# Plan: three ledger replicas in prod

Status: Draft

## Goal

The ledger keeps serving in prod while a node is drained. Today both replicas
can sit on the node being drained.

## Requirements

- Prod runs three replicas. Staging stays at two.
- A node drain never takes the ledger below two ready replicas in prod.
- The change ships the way every other app change does: a PR that Flux applies.

## Plan

1. **Patch the replica count in the prod overlay.** `apps/prod/kustomization.yaml`
   gets a patch that sets `spec.replicas: 3` on the `ledger` Deployment. The
   base stays at two.
2. **Add a PodDisruptionBudget in the prod overlay.** `apps/prod/pdb.yaml`, with
   `minAvailable: 2` and the selector `app: ledger`, listed under `resources`.
3. **Spread the replicas across nodes.** The same patch adds a topology spread
   constraint on `kubernetes.io/hostname` with `maxSkew: 1` and
   `whenUnsatisfiable: DoNotSchedule`.

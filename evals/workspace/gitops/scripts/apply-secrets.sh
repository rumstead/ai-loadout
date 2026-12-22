#!/usr/bin/env bash
set -euo pipefail

# usage: apply-secrets.sh <env>, with SOPS_AGE_KEY and KUBECONFIG set
for f in "secrets/$1"/*.enc.yaml; do
  sops --decrypt "$f" | kubectl apply -f -
done

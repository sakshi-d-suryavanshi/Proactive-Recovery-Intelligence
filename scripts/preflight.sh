#!/usr/bin/env bash
set -euo pipefail
EXPECTED="kind-proactive-recovery-3node"
ROOT="/mnt/c/Users/admin/Desktop/proactive-recovery-project"
echo "Project path: $(pwd)"
python3 --version
docker version --format '{{.Server.Version}}'
kubectl version --client
helm version --short
CTX="$(kubectl config current-context)"
echo "Current context: ${CTX}"
if [[ "${CTX}" != "${EXPECTED}" ]]; then echo "REFUSED: expected ${EXPECTED}; no cluster mutation performed." >&2; exit 2; fi
kubectl get nodes -o wide
echo "Preflight checks passed. This script did not mutate the cluster."

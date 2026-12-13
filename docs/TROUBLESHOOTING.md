# Troubleshooting
- Docker daemon unavailable: open Docker Desktop, enable WSL integration for this distro, then retry `docker version`.
- Wrong context: `kubectl config get-contexts`; switch only after confirming intended local cluster with `kubectl config use-context kind-proactive-recovery`.
- Nodes NotReady: `kubectl describe nodes`; inspect Docker Desktop resources and kind containers.
- Helm chart install fails: check `helm repo list`, DNS/network access and chart version; do not use `latest`.
- Prometheus endpoint empty: inspect services/pods in monitoring namespace and query metric discovery before assuming metric names.
- Chaos Mesh unavailable: confirm CRDs/controller health and namespace isolation; do not bypass preflight.
- Port-forward conflict: choose another local port and update PROMETHEUS_URL.

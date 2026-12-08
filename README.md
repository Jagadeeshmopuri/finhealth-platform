# FinHealth Enterprise Cloud, DevSecOps & GitOps Platform

A production-grade multi-tier microservice architecture demonstrating stateful Kubernetes workloads, Zero-Trust NetworkPolicies, NGINX Ingress routing, Prometheus/Grafana observability, ArgoCD GitOps delivery, and multi-environment Terraform IaC.

## Architecture Overview
- **Multi-Tier Backend (`api/` & `k8s/`):** Hardened non-root Python FastAPI service backed by **PostgreSQL** (`PersistentVolumeClaim` + `Secrets`) and **Redis** read-through caching.
- **Zero-Trust Security & Ingress (`k8s/network-policies.yaml`, `k8s/ingress.yaml`):** Isolates PostgreSQL (`5432`) and Redis (`6379`) to accept traffic exclusively from `finhealth-api`, exposed via NGINX Ingress (`finhealth.local`).
- **Observability (`k8s/servicemonitor.yaml`):** Instrumented with `/metrics` scraped by `kube-prometheus-stack` and visualized in Grafana.
- **GitOps Delivery (`gitops/argocd-app.yaml`):** Declarative continuous deployment and self-healing managed by **ArgoCD**.
- **Multi-Environment IaC & DevSecOps (`terraform/`, `.github/workflows/`):** Reusable Terraform modules (`dev` & `prod` with remote state locking) and automated **Trivy** CVE/IaC security gates.

## Quick Start (Local Kubernetes)

1. **Build the API Image:**
   ```bash
   docker build -t finhealth-api:v1 ./api
   ```
2. **Deploy Data & Application Layers:**
   ```bash
   kubectl apply -f k8s/data-layer.yaml
   kubectl apply -f k8s/api-layer.yaml
   kubectl apply -f k8s/network-policies.yaml
   ```
3. **Sync via ArgoCD (GitOps):**
   ```bash
   kubectl apply -f gitops/argocd-app.yaml
   ```
4. **Teardown Local Resources:**
   ```bash
   kubectl delete ns finhealth-prod monitoring ingress-nginx argocd
   ```

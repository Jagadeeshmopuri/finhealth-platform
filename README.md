# FinHealth Enterprise Cloud, DevSecOps & GitOps Platform

A production-grade multi-tier microservice architecture demonstrating stateful Kubernetes workloads, Zero-Trust NetworkPolicies, NGINX Ingress routing, Prometheus/Grafana observability, ArgoCD GitOps delivery, and multi-environment Terraform IaC.

---

## Business Motto & Real-World Use Case

> **"Fast, tamper-proof, and always-on financial transaction processing with zero-trust security and self-healing cloud operations."**

### What Business Problem Does This Solve?
Modern FinTech and healthcare billing platforms handle sensitive customer payment records where **downtime, slow response times, or data leaks directly cost money and trust**. FinHealth solves this by combining:
- **Instant Customer Experience:** Uses **Redis** in-memory caching alongside **FastAPI** to serve frequent transaction queries in milliseconds while persisting every record safely in **PostgreSQL**.
- **Strict Regulatory & Data Security:** Enforces non-root containers, Kubernetes **NetworkPolicies** (isolating database traffic), and automated **Trivy** vulnerability gates to meet compliance standards.
- **Zero-Downtime Operations:** Uses **ArgoCD (GitOps)** for automated, self-healing releases and **Prometheus + Grafana** for real-time health monitoring so engineering teams detect and resolve issues before customers are affected.

---

## Tech Stack & Tool Cheat Sheet (Plain-English Reference)

### 1. Application & Data Layer
- **Python & FastAPI:** Lightweight programming language and web framework used to build the API endpoints (`/transactions`, `/health`, `/metrics`).
- **PostgreSQL:** Permanent relational database that safely stores customer transactions on disk even if containers restart.
- **Redis:** Ultra-fast in-memory cache that remembers recent responses so the API avoids repeated database queries.

### 2. Containers, Orchestration & Storage
- **Docker:** Packs code and dependencies into a portable, non-root sealed container image (`finhealth-api:v1`) that runs identically anywhere.
- **Kubernetes (K8s):** Orchestration engine that runs containers, heals crashed Pods automatically, and manages internal service discovery.
- **Helm:** Package manager used to deploy infrastructure stacks (`ingress-nginx`, `kube-prometheus-stack`) cleanly.
- **PersistentVolumeClaim (PVC) & Secrets:** Reserves permanent disk storage for PostgreSQL and injects credentials securely without hardcoding.

### 3. Security & Networking
- **NetworkPolicy:** Internal Kubernetes firewall locking down PostgreSQL (`5432`) and Redis (`6379`) so only `finhealth-api` Pods can reach them.
- **NGINX Ingress:** Front-door traffic router mapping external domain requests (`finhealth.local`) to internal Kubernetes services.
- **Trivy:** Automated DevSecOps X-ray scanner in GitHub Actions checking Docker images and Terraform files for critical vulnerabilities.

### 4. Automation, GitOps & Cloud Infrastructure
- **GitHub Actions (CI):** Automated pipeline building the Docker image and running Trivy CVE/IaC scans on every push.
- **ArgoCD (GitOps):** Deployment autopilot inside Kubernetes that continuously watches GitHub, syncs updates, and self-heals manual cluster drift.
- **Terraform (IaC):** Reusable Infrastructure-as-Code modules (`dev` & `prod`) with Azure remote state locking.

### 5. Observability & Monitoring
- **Prometheus & ServiceMonitor:** Metrics collector scraping `/metrics` endpoints every 15 seconds to record CPU, memory, and HTTP request counts.
- **Grafana:** Visual control-room dashboard turning Prometheus metrics into real-time charts.

---

## Step-by-Step Commands (Quick Reference)

### 1. Build the Non-Root API Container
```bash
docker build -t finhealth-api:v1 ./api
```

### 2. Deploy Core Application, Database, Cache & Firewall Rules
```bash
kubectl apply -f k8s/data-layer.yaml
kubectl apply -f k8s/api-layer.yaml
kubectl apply -f k8s/network-policies.yaml
kubectl get pods,svc,pvc,networkpolicy -n finhealth-prod
```

### 3. Test API, PostgreSQL Persistence & Redis Caching
```bash
kubectl port-forward svc/finhealth-api-svc 8082:80 -n finhealth-prod &
curl -X POST http://127.0.0 -H "Content-Type: application/json" -d '{"customer": "Ravi Kumar", "amount": 2500.50}'
curl -s http://127.0.0
```
*(Interactive Swagger UI: `http://127.0.0`)*

### 4. Install & Access Prometheus + Grafana
```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --set prometheus.prometheusSpec.podMonitorSelectorNilUsesHelmValues=false --set prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues=false --set alertmanager.enabled=false
kubectl apply -f gitops/servicemonitor.yaml

# Retrieve Grafana admin password & open UI (http://127.0.0.1:3000)
kubectl get secret -n monitoring monitoring-grafana -o jsonpath="{.data.admin-password}" | base64 --decode ; echo
kubectl port-forward svc/monitoring-grafana 3000:80 -n monitoring &
```

### 5. Install & Access ArgoCD (GitOps Auto-Sync & Self-Heal)
```bash
kubectl create namespace argocd
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -f gitops/argocd-app.yaml

# Retrieve ArgoCD admin password & open UI (https://127.0.0.1:8085)
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d ; echo
kubectl port-forward svc/argocd-server -n argocd 8085:443 &
```

### 6. Clean Up Local Cluster Resources
```bash
pkill -f "kubectl port-forward" 2>/dev/null || true
kubectl delete ns finhealth-prod monitoring ingress-nginx argocd --ignore-not-found
```

# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the Resume Review Application to any Kubernetes cluster.

## 📋 Prerequisites

### Required Tools

- **kubectl** (v1.24+): Kubernetes command-line tool
- **Docker**: For building container images
- **Kubernetes Cluster**: One of the following:
  - **Local**: minikube, kind, or Docker Desktop with Kubernetes
  - **Cloud**: GKE, EKS, AKS, or other managed Kubernetes service

### Install kubectl

```bash
# macOS
brew install kubectl

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Windows
choco install kubernetes-cli
```

### Setup Local Kubernetes (Optional)

For local development, use minikube or kind:

```bash
# Option 1: minikube
brew install minikube
minikube start --cpus=4 --memory=8192

# Option 2: kind
brew install kind
kind create cluster --name resume-review
```

## 🏗️ Architecture

The deployment consists of:

- **Frontend**: Next.js application (2 replicas)
- **Backend**: FastAPI application (2 replicas)
- **Database**: PostgreSQL 15 (1 replica with persistent storage)
- **Ingress**: NGINX Ingress Controller for external access
- **Optional**: Ollama for LLM inference

## 🚀 Quick Start

### Step 1: Build Docker Images

From the project root:

```bash
# Build backend image
cd apps/backend
docker build -t resume-review-backend:latest .

# Build frontend image
cd ../frontend
docker build -t resume-review-frontend:latest .

# Return to project root
cd ../..
```

### Step 2: Load Images into Cluster (Local Only)

If using minikube or kind, load images into the cluster:

```bash
# For minikube
minikube image load resume-review-backend:latest
minikube image load resume-review-frontend:latest

# For kind
kind load docker-image resume-review-backend:latest --name resume-review
kind load docker-image resume-review-frontend:latest --name resume-review
```

### Step 3: Configure Secrets

**IMPORTANT**: Update the secrets in `k8s/secret.yaml` with your actual values before deploying to production.

```bash
# Generate a new secret (example for password)
echo -n "your-actual-password" | base64

# Update k8s/secret.yaml with the base64-encoded values
```

### Step 4: Deploy to Kubernetes

Use the automated deployment script:

```bash
./k8s/deploy.sh
```

Or deploy manually:

```bash
# Create namespace
kubectl apply -f k8s/namespace.yaml

# Create ConfigMap and Secret
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml

# Create PVC
kubectl apply -f k8s/postgres-pvc.yaml

# Deploy services
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl apply -f k8s/ingress.yaml
```

### Step 5: Verify Deployment

```bash
# Check all pods are running
kubectl get pods -n resume-review

# Check services
kubectl get svc -n resume-review

# Check ingress
kubectl get ingress -n resume-review
```

## 🌐 Accessing the Application

### Option 1: Port Forwarding (Recommended for Local Dev)

```bash
# Access frontend
kubectl port-forward svc/frontend 3000:3000 -n resume-review

# Access backend (API docs)
kubectl port-forward svc/backend 8000:8000 -n resume-review

# Then open:
# Frontend: http://localhost:3000
# Backend Swagger: http://localhost:8000/docs
```

### Option 2: Via Ingress

For local development with minikube:

```bash
# Enable ingress addon
minikube addons enable ingress

# Get minikube IP
minikube ip

# Add to /etc/hosts (replace <MINIKUBE_IP> with actual IP)
echo "<MINIKUBE_IP> resume-review.local" | sudo tee -a /etc/hosts

# Access application at:
# http://resume-review.local
```

For cloud deployments, update the `host` in `k8s/ingress.yaml` to your domain and configure DNS accordingly.

## 📁 Manifest Files

| File | Description |
|------|-------------|
| `namespace.yaml` | Creates the `resume-review` namespace |
| `configmap.yaml` | Non-sensitive environment variables |
| `secret.yaml` | Sensitive data (passwords, keys) |
| `postgres-pvc.yaml` | Persistent storage for PostgreSQL |
| `postgres.yaml` | PostgreSQL database deployment and service |
| `backend.yaml` | FastAPI backend deployment and service |
| `frontend.yaml` | Next.js frontend deployment and service |
| `ingress.yaml` | Ingress rules for external access |
| `optional/ollama.yaml` | Optional Ollama deployment for LLM |

## ⚙️ Configuration

### Environment Variables

Edit `k8s/configmap.yaml` to customize:

- Database connection settings
- LLM/Embedding models
- CORS allowed origins
- OpenTelemetry endpoint

### Secrets

Edit `k8s/secret.yaml` to set:

- Database passwords
- Session secrets
- JWT secrets
- API keys

Remember to base64 encode all values:

```bash
echo -n "your-secret-value" | base64
```

### Resource Limits

Adjust CPU/memory in deployment files based on your cluster capacity:

- `backend.yaml`: Backend resources
- `frontend.yaml`: Frontend resources
- `postgres.yaml`: Database resources

## 🔧 Common Operations

### Scaling

```bash
# Scale backend
kubectl scale deployment backend --replicas=3 -n resume-review

# Scale frontend
kubectl scale deployment frontend --replicas=3 -n resume-review
```

### View Logs

```bash
# Backend logs
kubectl logs -f deployment/backend -n resume-review

# Frontend logs
kubectl logs -f deployment/frontend -n resume-review

# PostgreSQL logs
kubectl logs -f deployment/postgres -n resume-review

# All pods with label
kubectl logs -f -l app=backend -n resume-review
```

### Execute Commands in Pods

```bash
# Connect to PostgreSQL
kubectl exec -it deployment/postgres -n resume-review -- psql -U postgres -d resume_matcher

# Shell into backend pod
kubectl exec -it deployment/backend -n resume-review -- /bin/bash
```

### Update Deployment

```bash
# After rebuilding images
docker build -t resume-review-backend:v2 apps/backend

# Update deployment
kubectl set image deployment/backend backend=resume-review-backend:v2 -n resume-review

# Or force rollout restart
kubectl rollout restart deployment/backend -n resume-review
```

### Check Deployment Status

```bash
# Deployment status
kubectl rollout status deployment/backend -n resume-review

# Pod details
kubectl describe pod -l app=backend -n resume-review

# Events
kubectl get events -n resume-review --sort-by='.lastTimestamp'
```

## 🔍 Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods -n resume-review

# Describe pod for events
kubectl describe pod <pod-name> -n resume-review

# Check logs
kubectl logs <pod-name> -n resume-review
```

### Image Pull Errors

For local development, ensure images are loaded into the cluster:

```bash
# minikube
minikube image load resume-review-backend:latest

# kind
kind load docker-image resume-review-backend:latest
```

### Database Connection Issues

```bash
# Check if PostgreSQL is ready
kubectl exec -it deployment/postgres -n resume-review -- pg_isready

# Verify database exists
kubectl exec -it deployment/postgres -n resume-review -- psql -U postgres -l

# Check service DNS
kubectl exec -it deployment/backend -n resume-review -- nslookup postgres
```

### Ingress Not Working

```bash
# Check ingress status
kubectl describe ingress resume-review-ingress -n resume-review

# Verify ingress controller is installed
kubectl get pods -n ingress-nginxa

# For minikube, enable ingress
minikube addons enable ingress
```

### Persistent Volume Issues

```bash
# Check PVC status
kubectl get pvc -n resume-review

# Describe PVC
kubectl describe pvc postgres-pvc -n resume-review

# Check available storage classes
kubectl get storageclass
```

## 🗑️ Cleanup

To remove all deployed resources:

```bash
# Using cleanup script
./k8s/cleanup.sh

# Or manually
kubectl delete namespace resume-review
```

This will delete all resources in the namespace, including persistent data.

## 🚀 Production Considerations

### Image Registry

For production, push images to a container registry:

```bash
# Tag images
docker tag resume-review-backend:latest your-registry/resume-review-backend:v1.0.0
docker tag resume-review-frontend:latest your-registry/resume-review-frontend:v1.0.0

# Push to registry
docker push your-registry/resume-review-backend:v1.0.0
docker push your-registry/resume-review-frontend:v1.0.0

# Update deployments to use registry images
# Change imagePullPolicy to Always in backend.yaml and frontend.yaml
```

### High Availability

- Use **StatefulSet** for PostgreSQL instead of Deployment
- Set up **database replication** for redundancy
- Increase **replica counts** for backend and frontend
- Configure **pod anti-affinity** to spread replicas across nodes

### Security

- Use **RBAC** to restrict access
- Enable **Pod Security Standards**
- Store secrets in **HashiCorp Vault** or cloud secret managers
- Enable **TLS/HTTPS** for ingress
- Use **NetworkPolicies** to restrict pod communication

### Monitoring

- Deploy **Prometheus** and **Grafana** for metrics
- Use **SigNoz** for distributed tracing
- Set up **alerts** for critical metrics
- Configure **liveness** and **readiness** probes

### Backup

```bash
# Backup PostgreSQL data
kubectl exec deployment/postgres -n resume-review -- pg_dump -U postgres resume_matcher > backup.sql

# Restore
kubectl exec -i deployment/postgres -n resume-review -- psql -U postgres resume_matcher < backup.sql
```

## 📚 Additional Resources

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
- [NGINX Ingress Controller](https://kubernetes.github.io/ingress-nginx/)
- [PostgreSQL on Kubernetes](https://www.postgresql.org/docs/current/index.html)

## 🆘 Support

If you encounter issues:

1. Check pod logs: `kubectl logs -f deployment/<name> -n resume-review`
2. Describe resources: `kubectl describe pod/<name> -n resume-review`
3. Check events: `kubectl get events -n resume-review`
4. Review the troubleshooting section above

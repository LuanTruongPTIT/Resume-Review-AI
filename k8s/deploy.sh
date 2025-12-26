#!/bin/bash

# Kubernetes Deployment Script for Resume Review App
# This script deploys all components in the correct order

set -e  # Exit on error

echo "🚀 Deploying Resume Review App to Kubernetes..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to wait for deployment to be ready
wait_for_deployment() {
  local namespace=$1
  local deployment=$2
  echo -e "${BLUE}⏳ Waiting for deployment/${deployment} to be ready...${NC}"
  kubectl wait --for=condition=available --timeout=300s deployment/${deployment} -n ${namespace}
  echo -e "${GREEN}✅ Deployment ${deployment} is ready${NC}"
}

# Function to wait for pod to be ready
wait_for_pod() {
  local namespace=$1
  local label=$2
  echo -e "${BLUE}⏳ Waiting for pods with label ${label} to be ready...${NC}"
  kubectl wait --for=condition=ready pod -l ${label} -n ${namespace} --timeout=300s
  echo -e "${GREEN}✅ Pods with label ${label} are ready${NC}"
}

# Step 1: Create namespace
echo -e "${BLUE}📦 Creating namespace...${NC}"
kubectl apply -f k8s/namespace.yaml
echo -e "${GREEN}✅ Namespace created${NC}"

# Step 2: Create ConfigMap and Secret
echo -e "${BLUE}⚙️  Creating ConfigMap and Secret...${NC}"
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
echo -e "${GREEN}✅ ConfigMap and Secret created${NC}"

# Step 3: Create PersistentVolumeClaim
echo -e "${BLUE}💾 Creating PersistentVolumeClaim...${NC}"
kubectl apply -f k8s/postgres-pvc.yaml
echo -e "${GREEN}✅ PersistentVolumeClaim created${NC}"

# Step 4: Deploy PostgreSQL
echo -e "${BLUE}🐘 Deploying PostgreSQL...${NC}"
kubectl apply -f k8s/postgres.yaml
wait_for_deployment "resume-review" "postgres"

# Step 5: Deploy Backend
echo -e "${BLUE}⚡ Deploying Backend...${NC}"
kubectl apply -f k8s/backend.yaml
wait_for_deployment "resume-review" "backend"

# Step 6: Deploy Frontend
echo -e "${BLUE}🎨 Deploying Frontend...${NC}"
kubectl app j06ly -f k8s/frontend.yaml
wait_for_deployment "resume-review" "frontend"

# Step 7: Create Ingress
echo -e "${BLUE}🌐 Creating Ingress...${NC}"
kubectl apply -f k8s/ingress.yaml
echo -e "${GREEN}✅ Ingress created${NC}"

# Optional: Deploy Ollama (uncomment to enable)
# echo -e "${BLUE}🤖 Deploying Ollama (optional)...${NC}"
# kubectl apply -f k8s/optional/ollama.yaml
# wait_for_deployment "resume-review" "ollama"

echo ""
echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo ""
echo -e "${YELLOW}📝 Next steps:${NC}"
echo "1. Check pod status:"
echo "   kubectl get pods -n resume-review"
echo ""
echo "2. Check services:"
echo "   kubectl get svc -n resume-review"
echo ""
echo "3. Access the application:"
echo "   - For local development (minikube/kind):"
echo "     kubectl port-forward svc/frontend 3000:3000 -n resume-review"
echo "     Then open: http://localhost:3000"
echo ""
echo "   - Via Ingress (if configured):"
echo "     Add to /etc/hosts: <cluster-ip> resume-review.local"
echo "     Then open: http://resume-review.local"
echo ""
echo "4. View logs:"
echo "   kubectl logs -f deployment/backend -n resume-review"
echo "   kubectl logs -f deployment/frontend -n resume-review"
echo ""
echo "5. View Swagger API docs:"
echo "   kubectl port-forward svc/backend 8000:8000 -n resume-review"
echo "   Then open: http://localhost:8000/docs"

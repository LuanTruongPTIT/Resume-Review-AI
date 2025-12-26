#!/bin/bash

# Kubernetes Cleanup Script for Resume Review App
# This script removes all deployed resources

set -e

echo "🧹 Cleaning up Resume Review App from Kubernetes..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

read -p "Are you sure you want to delete all resources? This will delete all data! (yes/no): " confirmation

if [ "$confirmation" != "yes" ]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo -e "${RED}Deleting all resources...${NC}"

# Delete in reverse order
kubectl delete -f k8s/ingress.yaml --ignore-not-found=true
kubectl delete -f k8s/frontend.yaml --ignore-not-found=true
kubectl delete -f k8s/backend.yaml --ignore-not-found=true
kubectl delete -f k8s/postgres.yaml --ignore-not-found=true
kubectl delete -f k8s/postgres-pvc.yaml --ignore-not-found=true
kubectl delete -f k8s/secret.yaml --ignore-not-found=true
kubectl delete -f k8s/configmap.yaml --ignore-not-found=true

# Optional: Delete Ollama
kubectl delete -f k8s/optional/ollama.yaml --ignore-not-found=true

# Delete namespace (this will delete everything in it)
kubectl delete -f k8s/namespace.yaml --ignore-not-found=true

echo -e "${GREEN}✅ Cleanup completed!${NC}"

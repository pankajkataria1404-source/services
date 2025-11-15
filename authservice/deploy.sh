#!/bin/bash

# GKE Deployment Script for authservice
# This script automates the deployment process to GKE

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${PROJECT_ID:-}"
REGION="${REGION:-asia-south2}"
CLUSTER_NAME="${CLUSTER_NAME:-authservice-cluster}"
NAMESPACE="${NAMESPACE:-authservice}"
REPOSITORY="${REPOSITORY:-sentiment-repo}"
IMAGE_NAME="${IMAGE_NAME:-authservice}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  GKE Deployment Script for authservice${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if PROJECT_ID is set
if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}ERROR: PROJECT_ID environment variable is not set${NC}"
    echo "Usage: PROJECT_ID=your-project-id ./deploy.sh"
    exit 1
fi

echo -e "${YELLOW}Configuration:${NC}"
echo "  Project ID: $PROJECT_ID"
echo "  Region: $REGION"
echo "  Cluster: $CLUSTER_NAME"
echo "  Namespace: $NAMESPACE"
echo "  Repository: $REPOSITORY"
echo ""

# Step 1: Build and push Docker image
echo -e "${GREEN}Step 1: Building Docker image...${NC}"
IMAGE_TAG="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/${IMAGE_NAME}:latest"
docker build -t "$IMAGE_TAG" .

echo -e "${GREEN}Step 2: Pushing Docker image to Artifact Registry...${NC}"
docker push "$IMAGE_TAG"

# Step 3: Get cluster credentials
echo -e "${GREEN}Step 3: Getting GKE cluster credentials...${NC}"
gcloud container clusters get-credentials "$CLUSTER_NAME" --region "$REGION" --project "$PROJECT_ID"

# Step 4: Apply Kubernetes manifests
echo -e "${GREEN}Step 4: Applying Kubernetes manifests...${NC}"
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Step 5: Update deployment image
echo -e "${GREEN}Step 5: Updating deployment image...${NC}"
kubectl set image -n "$NAMESPACE" deployment/authservice \
  authservice="$IMAGE_TAG"

# Step 6: Wait for rollout
echo -e "${GREEN}Step 6: Waiting for deployment rollout...${NC}"
kubectl rollout status -n "$NAMESPACE" deployment/authservice --timeout=5m

# Step 7: Get service information
echo -e "${GREEN}Step 7: Deployment Status${NC}"
echo ""
kubectl get pods -n "$NAMESPACE"
echo ""
kubectl get svc -n "$NAMESPACE"
echo ""

# Get external IP if available
EXTERNAL_IP=$(kubectl get svc authservice -n "$NAMESPACE" -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "")
if [ -n "$EXTERNAL_IP" ]; then
    echo -e "${GREEN}✅ Deployment successful!${NC}"
    echo -e "${GREEN}External IP: http://${EXTERNAL_IP}${NC}"
    echo ""
    echo "Test the deployment:"
    echo "  curl http://${EXTERNAL_IP}/api/health"
else
    echo -e "${YELLOW}⚠️  External IP not yet assigned. It may take a few minutes.${NC}"
    echo "Check status with: kubectl get svc -n $NAMESPACE"
fi


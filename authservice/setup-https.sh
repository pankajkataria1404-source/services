#!/bin/bash

# HTTPS Setup Script for authservice
# This script sets up HTTPS using Google Cloud Load Balancer with managed SSL certificate

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  HTTPS Setup for authservice${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if domain is provided
if [ -z "$1" ]; then
    echo -e "${YELLOW}Usage: ./setup-https.sh <domain>${NC}"
    echo "Example: ./setup-https.sh auth.yourdomain.com"
    echo ""
    echo "If you don't have a domain, you can:"
    echo "  1. Get a free domain from Freenom or No-IP"
    echo "  2. Use a subdomain from a domain you own"
    echo "  3. Buy a domain (Google Domains, Namecheap, etc.)"
    exit 1
fi

DOMAIN=$1
echo -e "${GREEN}Domain: ${DOMAIN}${NC}"
echo ""

# Step 1: Create static IP
echo -e "${GREEN}Step 1: Creating static IP address...${NC}"
if gcloud compute addresses describe authservice-ip --global &>/dev/null; then
    echo "Static IP already exists"
else
    gcloud compute addresses create authservice-ip --global
fi

STATIC_IP=$(gcloud compute addresses describe authservice-ip --global --format="value(address)")
echo -e "${GREEN}✅ Static IP: ${STATIC_IP}${NC}"
echo ""
echo -e "${YELLOW}📝 IMPORTANT: Update your DNS:${NC}"
echo -e "   Add A record: ${DOMAIN} → ${STATIC_IP}"
echo -e "   Wait for DNS propagation (5-30 minutes)"
echo ""
read -p "Press Enter after you've updated DNS and it's propagated..."

# Step 2: Update managed certificate
echo -e "${GREEN}Step 2: Creating managed certificate...${NC}"
sed "s/auth.yourdomain.com/${DOMAIN}/g" k8s/managed-certificate.yaml > /tmp/managed-cert.yaml
kubectl apply -f /tmp/managed-cert.yaml
rm /tmp/managed-cert.yaml
echo "✅ Managed certificate created"

# Step 3: Update ingress
echo -e "${GREEN}Step 3: Creating HTTPS ingress...${NC}"
sed "s/auth.yourdomain.com/${DOMAIN}/g" k8s/ingress-https.yaml > /tmp/ingress-https.yaml
kubectl apply -f /tmp/ingress-https.yaml
rm /tmp/ingress-https.yaml
echo "✅ HTTPS ingress created"

# Step 4: Wait for certificate
echo ""
echo -e "${YELLOW}Step 4: Waiting for certificate provisioning...${NC}"
echo "This can take 10-15 minutes. Checking status..."
echo ""

for i in {1..30}; do
    STATUS=$(kubectl get managedcertificate authservice-cert -n authservice -o jsonpath='{.status.certificateStatus}' 2>/dev/null || echo "Pending")
    echo -n "."
    
    if [ "$STATUS" = "Active" ]; then
        echo ""
        echo -e "${GREEN}✅ Certificate is Active!${NC}"
        break
    fi
    
    sleep 10
done

echo ""
echo -e "${GREEN}Step 5: Verifying HTTPS...${NC}"
echo "Testing: https://${DOMAIN}/api/health"
curl -s https://${DOMAIN}/api/health || echo "HTTPS not ready yet. Wait a few more minutes."

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  HTTPS Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Your service is now available at:"
echo -e "${GREEN}  https://${DOMAIN}${NC}"
echo ""
echo "Test endpoints:"
echo "  curl https://${DOMAIN}/api/health"
echo "  curl https://${DOMAIN}/api/hello"


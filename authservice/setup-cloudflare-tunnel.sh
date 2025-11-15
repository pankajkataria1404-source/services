#!/bin/bash

# Cloudflare Tunnel Setup for HTTPS (No Domain Required)
# This creates a secure HTTPS tunnel to your authservice

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Cloudflare Tunnel Setup${NC}"
echo -e "${GREEN}  (HTTPS without domain)${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if cloudflared is installed
if ! command -v cloudflared &> /dev/null; then
    echo -e "${YELLOW}cloudflared is not installed.${NC}"
    echo ""
    echo "Install it with:"
    echo "  brew install cloudflared"
    echo ""
    echo "Or download from:"
    echo "  https://github.com/cloudflare/cloudflared/releases"
    exit 1
fi

# Get service IP
SERVICE_IP=$(kubectl get svc authservice -n authservice -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "34.131.147.179")

echo -e "${GREEN}Service IP: ${SERVICE_IP}${NC}"
echo ""
echo "This will create a secure HTTPS tunnel to your service."
echo "You'll get a URL like: https://xxxxx.trycloudflare.com"
echo ""
read -p "Press Enter to continue..."

echo ""
echo -e "${GREEN}Starting Cloudflare Tunnel...${NC}"
echo ""
echo "This will:"
echo "  1. Open browser for authentication (if needed)"
echo "  2. Create secure HTTPS tunnel"
echo "  3. Give you an HTTPS URL"
echo ""
echo -e "${YELLOW}Note: Press Ctrl+C to stop the tunnel${NC}"
echo ""

# Start tunnel
cloudflared tunnel --url http://${SERVICE_IP}:80


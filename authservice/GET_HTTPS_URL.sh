#!/bin/bash

# Quick script to get the current HTTPS URL from the tunnel

if [ -f "cloudflare-tunnel.log" ]; then
    URL=$(grep -oE "https://[a-z0-9-]+\.trycloudflare\.com" cloudflare-tunnel.log | head -1)
    if [ -n "$URL" ]; then
        echo "🔒 Your HTTPS URL:"
        echo "$URL"
        echo ""
        echo "Test it:"
        echo "  curl $URL/api/health"
    else
        echo "URL not found in log. Starting tunnel to get URL..."
        cloudflared tunnel --url http://34.131.147.179:80 2>&1 | grep -E "trycloudflare|https://" | head -3
    fi
else
    echo "Tunnel log not found. Starting tunnel..."
    cloudflared tunnel --url http://34.131.147.179:80 2>&1 | grep -E "trycloudflare|https://" | head -3
fi


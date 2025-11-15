# HTTPS Quick Setup Guide

## 🎯 Goal
Enable HTTPS for authservice using Google Cloud Load Balancer with managed SSL certificate.

## 📋 Prerequisites

1. **Domain Name Required**
   - You need a domain (e.g., `yourdomain.com`)
   - Subdomain for auth service (e.g., `auth.yourdomain.com`)
   - DNS access to create A record

2. **If you don't have a domain:**
   - Option A: Get a free domain from [Freenom](https://www.freenom.com/) or [No-IP](https://www.noip.com/)
   - Option B: Use a subdomain from a domain you own
   - Option C: Buy a domain (Google Domains, Namecheap, etc.)

## 🚀 Setup Steps

### Step 1: Create Static IP Address

```bash
# Create a global static IP
gcloud compute addresses create authservice-ip --global

# Get the IP address
STATIC_IP=$(gcloud compute addresses describe authservice-ip --global --format="value(address)")
echo "Static IP: $STATIC_IP"
echo "You'll need to point your domain to this IP: $STATIC_IP"
```

### Step 2: Update Domain DNS

1. **Go to your domain registrar's DNS settings**
2. **Add an A record:**
   - **Name/Host:** `auth` (or `@` for root domain)
   - **Type:** `A`
   - **Value:** `<STATIC_IP>` (from Step 1)
   - **TTL:** 3600 (or default)

3. **Wait for DNS propagation** (5-30 minutes)
   - Verify: `nslookup auth.yourdomain.com` or `dig auth.yourdomain.com`

### Step 3: Update Kubernetes Manifests

**Update `k8s/managed-certificate.yaml`:**
- Replace `auth.yourdomain.com` with your actual domain

**Update `k8s/ingress-https.yaml`:**
- Replace `auth.yourdomain.com` with your actual domain

### Step 4: Apply Kubernetes Resources

```bash
cd authservice

# Apply managed certificate
kubectl apply -f k8s/managed-certificate.yaml

# Apply HTTPS ingress
kubectl apply -f k8s/ingress-https.yaml

# Check status
kubectl get managedcertificate -n authservice
kubectl get ingress -n authservice
```

### Step 5: Wait for Certificate Provisioning

```bash
# Check certificate status (takes 10-15 minutes)
kubectl describe managedcertificate authservice-cert -n authservice

# Look for: Status: Active
```

### Step 6: Test HTTPS

```bash
# Test HTTPS endpoint
curl https://auth.yourdomain.com/api/health

# Should return: {"service":"authservice","status":"UP"}
```

## 🔍 Verification

```bash
# Check ingress
kubectl get ingress -n authservice

# Check certificate
kubectl describe managedcertificate authservice-cert -n authservice

# Test endpoints
curl https://auth.yourdomain.com/api/health
curl https://auth.yourdomain.com/api/hello
```

## ⚠️ Important Notes

1. **DNS Propagation:** Can take 5-30 minutes
2. **Certificate Provisioning:** Can take 10-15 minutes
3. **Domain Verification:** Google needs to verify domain ownership via DNS
4. **HTTP Redirect:** The ingress is configured to only allow HTTPS

## 🛠️ Troubleshooting

### Certificate not provisioning?

```bash
# Check certificate status
kubectl describe managedcertificate authservice-cert -n authservice

# Common issues:
# - DNS not pointing to static IP
# - DNS not propagated yet
# - Domain not accessible
```

### DNS not resolving?

```bash
# Check DNS
nslookup auth.yourdomain.com
dig auth.yourdomain.com

# Verify it points to your static IP
```

### Ingress not working?

```bash
# Check ingress
kubectl describe ingress authservice-ingress-https -n authservice

# Check events
kubectl get events -n authservice --sort-by='.lastTimestamp'
```

## 📝 Alternative: Without Domain (Testing Only)

If you don't have a domain and just want to test HTTPS locally:

1. **Use self-signed certificate** (browsers will show warning)
2. **Use ngrok or similar** for temporary HTTPS tunnel
3. **Use Cloudflare Tunnel** for free HTTPS

But for production, you **MUST** have a real domain with valid SSL certificate.

## ✅ Success Criteria

- ✅ Static IP created
- ✅ DNS A record pointing to static IP
- ✅ Managed certificate created
- ✅ Ingress configured
- ✅ Certificate status: Active
- ✅ HTTPS endpoint responding
- ✅ Browser shows padlock icon

---

**Ready to proceed?** Let me know your domain name and I'll help you set it up!


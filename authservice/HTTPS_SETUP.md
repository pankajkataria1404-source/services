# HTTPS Setup Guide for authservice

## ⚠️ Current Status: HTTP (NOT SECURE)

Your authservice is currently accessible via **HTTP only**, which means:
- ❌ All data is sent in **plain text**
- ❌ Passwords can be intercepted
- ❌ JWT tokens can be stolen
- ❌ User credentials are vulnerable

**Current URL:** `http://34.131.147.179` (NOT SECURE)

---

## 🔒 Why HTTPS is Critical

### HTTP Risks:
- **Man-in-the-Middle Attacks:** Attackers can intercept traffic
- **Password Theft:** Login credentials visible in plain text
- **Token Theft:** JWT tokens can be stolen and reused
- **Data Tampering:** Request/response can be modified
- **Browser Warnings:** Modern browsers flag HTTP as insecure

### HTTPS Benefits:
- ✅ **Encryption:** All data is encrypted in transit
- ✅ **Authentication:** Verifies server identity
- ✅ **Integrity:** Prevents data tampering
- ✅ **Trust:** Users see the padlock icon
- ✅ **SEO:** Google favors HTTPS sites

---

## 🚀 Solution: Enable HTTPS

There are several ways to enable HTTPS for your GKE deployment:

### Option 1: Google Cloud Load Balancer with SSL Certificate (Recommended)

This is the easiest and most secure option for production.

#### Steps:

1. **Create a Static IP Address:**
   ```bash
   gcloud compute addresses create authservice-ip \
     --global
   
   # Get the IP
   gcloud compute addresses describe authservice-ip --global
   ```

2. **Create a Managed SSL Certificate:**
   ```bash
   # First, update your Ingress to use the static IP
   # Then create the certificate
   gcloud compute ssl-certificates create authservice-ssl \
     --domains=your-domain.com \
     --global
   ```

3. **Update Ingress with TLS:**
   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: authservice-ingress
     namespace: authservice
     annotations:
       kubernetes.io/ingress.class: "gce"
       kubernetes.io/ingress.global-static-ip-name: "authservice-ip"
       networking.gke.io/managed-certificates: "authservice-ssl"
   spec:
     rules:
     - host: your-domain.com
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service:
               name: authservice
               port:
                 number: 80
   ```

4. **Point your domain to the static IP:**
   - Add an A record in your DNS: `your-domain.com → <static-ip>`

---

### Option 2: NGINX Ingress Controller with Let's Encrypt (Free SSL)

This uses cert-manager for automatic SSL certificate management.

#### Steps:

1. **Install NGINX Ingress Controller:**
   ```bash
   kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml
   ```

2. **Install cert-manager:**
   ```bash
   kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
   ```

3. **Create ClusterIssuer for Let's Encrypt:**
   ```yaml
   apiVersion: cert-manager.io/v1
   kind: ClusterIssuer
   metadata:
     name: letsencrypt-prod
   spec:
     acme:
       server: https://acme-v02.api.letsencrypt.org/directory
       email: your-email@example.com
       privateKeySecretRef:
         name: letsencrypt-prod
       solvers:
       - http01:
           ingress:
             class: nginx
   ```

4. **Update Ingress with cert-manager:**
   ```yaml
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: authservice-ingress
     namespace: authservice
     annotations:
       kubernetes.io/ingress.class: "nginx"
       cert-manager.io/cluster-issuer: "letsencrypt-prod"
   spec:
     tls:
     - hosts:
       - your-domain.com
       secretName: authservice-tls
     rules:
     - host: your-domain.com
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service:
               name: authservice
               port:
                 number: 80
   ```

---

### Option 3: Cloud Endpoints / API Gateway

Use Google Cloud Endpoints for API management and SSL termination.

---

### Option 4: Application-Level HTTPS (Not Recommended)

Configure HTTPS directly in the Spring Boot application (requires certificate management).

---

## 📋 Quick Setup: Google Managed Certificate (Easiest)

### Prerequisites:
- A domain name (e.g., `auth.yourdomain.com`)
- DNS access to create A record

### Steps:

1. **Create Static IP:**
   ```bash
   gcloud compute addresses create authservice-ip --global
   STATIC_IP=$(gcloud compute addresses describe authservice-ip --global --format="value(address)")
   echo "Static IP: $STATIC_IP"
   ```

2. **Create Managed Certificate:**
   ```bash
   kubectl apply -f - <<EOF
   apiVersion: networking.gke.io/v1
   kind: ManagedCertificate
   metadata:
     name: authservice-cert
     namespace: authservice
   spec:
     domains:
       - auth.yourdomain.com
   EOF
   ```

3. **Update Ingress:**
   ```bash
   kubectl apply -f - <<EOF
   apiVersion: networking.k8s.io/v1
   kind: Ingress
   metadata:
     name: authservice-ingress
     namespace: authservice
     annotations:
       kubernetes.io/ingress.class: "gce"
       kubernetes.io/ingress.global-static-ip-name: "authservice-ip"
       networking.gke.io/managed-certificates: "authservice-cert"
   spec:
     rules:
     - host: auth.yourdomain.com
       http:
         paths:
         - path: /
           pathType: Prefix
           backend:
             service:
               name: authservice
               port:
                 number: 80
   EOF
   ```

4. **Update DNS:**
   - Add A record: `auth.yourdomain.com → $STATIC_IP`
   - Wait for DNS propagation (5-30 minutes)

5. **Verify:**
   ```bash
   # Wait for certificate provisioning (can take 10-15 minutes)
   kubectl describe managedcertificate authservice-cert -n authservice
   
   # Test HTTPS
   curl https://auth.yourdomain.com/api/health
   ```

---

## 🔍 Current Security Status

### What's Exposed:
- ❌ Login credentials (username/password)
- ❌ JWT tokens
- ❌ User data
- ❌ API responses

### Risk Level: **HIGH** ⚠️

**Recommendation:** Enable HTTPS immediately before using in production!

---

## ✅ Security Checklist

- [ ] Enable HTTPS (choose one method above)
- [ ] Use a valid domain name
- [ ] Set up SSL certificate
- [ ] Configure Ingress with TLS
- [ ] Update DNS records
- [ ] Test HTTPS endpoints
- [ ] Redirect HTTP to HTTPS (optional but recommended)
- [ ] Update API documentation with HTTPS URLs
- [ ] Test all endpoints over HTTPS

---

## 🛡️ Additional Security Measures

Even with HTTPS, consider:

1. **Rate Limiting:** Prevent brute force attacks
2. **CORS Configuration:** Restrict cross-origin requests
3. **Security Headers:** Add security headers in responses
4. **Token Expiration:** Use short-lived JWT tokens
5. **Password Policies:** Enforce strong passwords
6. **Monitoring:** Set up alerts for suspicious activity

---

## 📚 Resources

- [Google Cloud SSL Certificates](https://cloud.google.com/load-balancing/docs/ssl-certificates)
- [GKE Ingress](https://cloud.google.com/kubernetes-engine/docs/how-to/ingress)
- [Let's Encrypt](https://letsencrypt.org/)
- [cert-manager Documentation](https://cert-manager.io/docs/)

---

## ⚠️ Important Note

**Do NOT use HTTP for production!** 

Your current setup is fine for:
- ✅ Development/testing
- ✅ Internal testing
- ✅ Proof of concept

But for production:
- ❌ Must use HTTPS
- ❌ Must have valid SSL certificate
- ❌ Must use a domain name (not IP address)

---

**Next Step:** Choose one of the HTTPS setup options above and implement it!


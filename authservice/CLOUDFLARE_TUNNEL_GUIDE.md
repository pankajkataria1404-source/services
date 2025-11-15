# Cloudflare Tunnel Setup Guide

## ✅ HTTPS Without Domain - Using Cloudflare Tunnel

Cloudflare Tunnel provides **real HTTPS** without needing a domain name or exposing ports.

---

## 🚀 Quick Start

### Step 1: Install cloudflared

```bash
brew install cloudflared
```

### Step 2: Start Tunnel

```bash
cd authservice
./setup-cloudflare-tunnel.sh
```

Or manually:
```bash
cloudflared tunnel --url http://34.131.147.179:80
```

### Step 3: Get Your HTTPS URL

After starting, you'll see output like:
```
+--------------------------------------------------------------------------------------------+
|  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable): |
|  https://xxxxx-xxxx-xxxx.trycloudflare.com                                                |
+--------------------------------------------------------------------------------------------+
```

**That's your HTTPS URL!** 🎉

---

## 📋 What You Get

- ✅ **Real HTTPS** (not self-signed)
- ✅ **Free** (no cost)
- ✅ **No domain needed**
- ✅ **Secure encryption**
- ✅ **Works immediately**

**Example URL:** `https://authservice-xxxxx.trycloudflare.com`

---

## 🔧 Usage

### Start Tunnel (Interactive)

```bash
cloudflared tunnel --url http://34.131.147.179:80
```

This will:
1. Generate a random HTTPS URL
2. Create secure tunnel
3. Keep running until you press Ctrl+C

### Start Tunnel (Background)

```bash
nohup cloudflared tunnel --url http://34.131.147.179:80 > cloudflare.log 2>&1 &
```

### Stop Tunnel

```bash
# Find process
ps aux | grep cloudflared

# Kill process
kill <PID>
```

---

## 🧪 Test Your HTTPS Service

Once you have your HTTPS URL:

```bash
# Health check
curl https://xxxxx.trycloudflare.com/api/health

# Register user
curl -X POST https://xxxxx.trycloudflare.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"Test123456!"}'
```

---

## ⚙️ Advanced: Named Tunnel (Persistent)

For a persistent tunnel that doesn't change URLs:

### 1. Login to Cloudflare

```bash
cloudflared tunnel login
```

This opens a browser to authenticate.

### 2. Create Named Tunnel

```bash
cloudflared tunnel create authservice
```

### 3. Configure Tunnel

Create `config.yml`:
```yaml
tunnel: <tunnel-id>
credentials-file: /Users/pankajkataria/.cloudflared/<tunnel-id>.json

ingress:
  - hostname: authservice-<random>.trycloudflare.com
    service: http://34.131.147.179:80
  - service: http_status:404
```

### 4. Run Tunnel

```bash
cloudflared tunnel run authservice
```

---

## 🔍 Troubleshooting

### Tunnel not starting?

```bash
# Check if cloudflared is installed
cloudflared --version

# Check service IP
kubectl get svc authservice -n authservice
```

### Can't connect?

```bash
# Verify service is accessible
curl http://34.131.147.179/api/health

# Check tunnel logs
tail -f cloudflare.log
```

### URL not working?

- Wait a few seconds for DNS propagation
- Try the URL in a browser
- Check tunnel is still running: `ps aux | grep cloudflared`

---

## 📝 Notes

### Limitations:
- ⚠️ URLs are **temporary** (change when tunnel restarts)
- ⚠️ Free tier has rate limits
- ⚠️ Not for high-traffic production

### For Production:
- Get a real domain
- Use Google Managed Certificate
- Set up proper Ingress with TLS

### For Development/Testing:
- ✅ Perfect for testing HTTPS
- ✅ Great for demos
- ✅ Secure for development

---

## ✅ Current Setup

**Service IP:** `34.131.147.179`  
**Tunnel Command:** `cloudflared tunnel --url http://34.131.147.179:80`

**To start tunnel:**
```bash
cd authservice
./setup-cloudflare-tunnel.sh
```

---

## 🎯 Next Steps

1. **Start the tunnel** (get your HTTPS URL)
2. **Test all APIs** over HTTPS
3. **Verify security** (check browser padlock)
4. **For production:** Get a domain and set up proper HTTPS

---

**Your service will be accessible via HTTPS immediately!** 🔒


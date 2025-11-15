# Start HTTPS Tunnel - Quick Guide

## 🚀 Get Your HTTPS URL

### Method 1: Run the Script

```bash
cd authservice
./setup-cloudflare-tunnel.sh
```

### Method 2: Run Manually

```bash
cloudflared tunnel --url http://34.131.147.179:80
```

## 📋 What Happens

1. **Tunnel starts** - Takes 5-10 seconds
2. **You'll see output like:**
   ```
   +--------------------------------------------------------------------------------------------+
   |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable): |
   |  https://authservice-xxxxx-xxxx.trycloudflare.com                                         |
   +--------------------------------------------------------------------------------------------+
   ```
3. **Copy that HTTPS URL** - That's your secure endpoint!

## ✅ Test Your HTTPS Service

Once you have the URL (e.g., `https://authservice-xxxxx.trycloudflare.com`):

```bash
# Health check
curl https://authservice-xxxxx.trycloudflare.com/api/health

# Register user
curl -X POST https://authservice-xxxxx.trycloudflare.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"Test123456!"}'
```

## 🔒 Security Status

- ✅ **Real HTTPS** (not self-signed)
- ✅ **Encrypted connection**
- ✅ **Secure for testing**
- ✅ **Free to use**

## ⚠️ Important Notes

- The tunnel runs until you press **Ctrl+C**
- The URL changes each time you restart the tunnel
- For a permanent URL, set up a named tunnel (see guide)

## 🛑 Stop the Tunnel

Press `Ctrl+C` in the terminal where it's running.

---

**Ready to start?** Run: `./setup-cloudflare-tunnel.sh`


# How to Secure JWT Secret - Complete Guide

## 🔐 Current Status

Your JWT secret is currently:
- ❌ **Exposed in Git history** (old secret: `mySecretKey...`)
- ✅ **Using environment variable support** (can override with `JWT_SECRET`)
- ⚠️ **Default fallback still exposed** in `application.properties`

## 🎯 Best Practices for Securing JWT Secrets

### 1. Use Environment Variables (Current Implementation)

**✅ Your setup already supports this!**

Your `application.properties` now uses:
```properties
jwt.secret=${JWT_SECRET:fallback_value}
```

This means:
- If `JWT_SECRET` environment variable is set → Uses that
- If not set → Falls back to default (for development)

**To use:**
```bash
export JWT_SECRET='your-secure-secret-here'
./mvnw spring-boot:run
```

### 2. Remove Hardcoded Defaults (Recommended for Production)

For production, you should **remove the default fallback**:

```properties
# Instead of:
jwt.secret=${JWT_SECRET:mySecretKey...}

# Use:
jwt.secret=${JWT_SECRET}
```

This forces the environment variable to be set, preventing accidental use of exposed secrets.

### 3. Use Secret Management Systems (Production)

#### Option A: Environment Variables
- Set in your deployment platform (Heroku, AWS, Docker, etc.)
- Never committed to Git
- Easy to rotate

#### Option B: Kubernetes Secrets
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: jwt-secret
type: Opaque
data:
  jwt-secret: <base64-encoded-secret>
```

#### Option C: AWS Secrets Manager / HashiCorp Vault
- Centralized secret management
- Automatic rotation
- Audit logging

#### Option D: Docker Secrets
```dockerfile
# In docker-compose.yml
secrets:
  jwt_secret:
    external: true

services:
  authservice:
    secrets:
      - jwt_secret
```

### 4. Generate Strong Secrets

```bash
# Generate a secure random secret (at least 32 characters)
openssl rand -base64 32

# Or use UUID
uuidgen

# Or use Python
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Requirements:**
- Minimum 32 characters (for HS256)
- Random and unpredictable
- Unique per environment (dev, staging, prod)

### 5. Never Commit Secrets to Git

**Current Protection:**
- ✅ `.env` files are in `.gitignore`
- ✅ `application.properties` uses environment variables
- ❌ Default fallback values still in Git (should be removed for production)

**What NOT to do:**
```properties
# ❌ DON'T DO THIS:
jwt.secret=my-super-secret-key-that-everyone-knows

# ✅ DO THIS:
jwt.secret=${JWT_SECRET}
```

### 6. Use Different Secrets Per Environment

**Development:**
```bash
export JWT_SECRET='dev-secret-for-local-testing-only'
```

**Staging:**
```bash
export JWT_SECRET='staging-secret-different-from-dev'
```

**Production:**
```bash
export JWT_SECRET='production-secret-strong-and-unique'
```

## 🔧 Implementation Steps

### Step 1: Remove Default Fallback (Production)

Update `application.properties`:

```properties
# Remove default fallback:
jwt.secret=${JWT_SECRET}
```

Then if `JWT_SECRET` is not set, Spring Boot will fail to start - forcing you to set it.

### Step 2: Set Environment Variable

**Linux/macOS:**
```bash
export JWT_SECRET='your-secure-secret-here'
```

**Windows (PowerShell):**
```powershell
$env:JWT_SECRET='your-secure-secret-here'
```

**Windows (CMD):**
```cmd
set JWT_SECRET=your-secure-secret-here
```

### Step 3: Verify It Works

```bash
# Check if variable is set
echo $JWT_SECRET

# Start service - it should use the secret
cd authservice
./mvnw spring-boot:run
```

### Step 4: Use in Different Environments

**Development (.env file):**
```bash
# Create .env in each service
echo "JWT_SECRET=dev-secret-local-testing" > authservice/.env
```

**Docker:**
```yaml
# docker-compose.yml
services:
  authservice:
    environment:
      - JWT_SECRET=${JWT_SECRET}
    env_file:
      - .env
```

**Kubernetes:**
```yaml
# deployment.yaml
env:
  - name: JWT_SECRET
    valueFrom:
      secretKeyRef:
        name: jwt-secret
        key: jwt-secret
```

**Cloud Platforms:**

**Heroku:**
```bash
heroku config:set JWT_SECRET='your-secret' -a your-app
```

**AWS Elastic Beanstalk:**
```bash
eb setenv JWT_SECRET='your-secret'
```

**Google Cloud Run:**
```bash
gcloud run services update SERVICE_NAME \
  --set-env-vars JWT_SECRET='your-secret'
```

## 🛡️ Security Checklist

- [ ] Generate a strong random secret (32+ characters)
- [ ] Remove hardcoded defaults from production configs
- [ ] Set `JWT_SECRET` environment variable
- [ ] Verify `.env` files are in `.gitignore`
- [ ] Never commit secrets to Git
- [ ] Use different secrets per environment
- [ ] Rotate secrets periodically
- [ ] Use secret management tools in production
- [ ] Monitor for unauthorized token usage
- [ ] Set up alerts for authentication failures

## 🔄 Rotating Secrets

### When to Rotate:
- If secret is exposed/compromised
- Periodically (every 90 days recommended)
- After security incidents
- When team members leave

### How to Rotate:

1. **Generate new secret:**
   ```bash
   openssl rand -base64 32
   ```

2. **Update environment variable:**
   ```bash
   export JWT_SECRET='new-secret-here'
   ```

3. **Restart services:**
   - All existing tokens become invalid
   - Users need to re-authenticate

4. **Notify users:**
   - Inform users they need to login again
   - Monitor for authentication errors

## 📋 Example Production Setup

### application.properties (Production)
```properties
# No default fallback - forces environment variable
jwt.secret=${JWT_SECRET}
jwt.expiration=86400000  # 24 hours
```

### Docker Compose (Production)
```yaml
version: '3.8'
services:
  authservice:
    image: authservice:latest
    environment:
      - JWT_SECRET=${JWT_SECRET}
    env_file:
      - .env.production  # Not in Git

  sentiment-data-service:
    image: sentiment-data-service:latest
    environment:
      - JWT_SECRET=${JWT_SECRET}  # Same secret for both
    env_file:
      - .env.production
```

### Kubernetes Secret
```bash
# Create secret
kubectl create secret generic jwt-secret \
  --from-literal=jwt-secret='your-secret-here'

# Use in deployment
env:
  - name: JWT_SECRET
    valueFrom:
      secretKeyRef:
        name: jwt-secret
        key: jwt-secret
```

## ⚠️ Current Risk Assessment

**High Risk:**
- Old secret (`mySecretKey...`) is in Git history
- Anyone with repo access can generate valid tokens

**Medium Risk:**
- Default fallback still in properties files
- Could accidentally use exposed secret

**Low Risk (After Fixes):**
- Using environment variables ✅
- `.env` files ignored ✅
- Template files safe ✅

## ✅ Recommended Actions

1. **Immediate:**
   - ✅ Use new secret (already generated)
   - Set `JWT_SECRET` environment variable
   - Restart services with new secret

2. **Short-term:**
   - Remove default fallback from production configs
   - Add validation to fail if secret not set
   - Document secret management process

3. **Long-term:**
   - Implement secret management system
   - Set up secret rotation schedule
   - Add monitoring for authentication anomalies

## 📚 Additional Resources

- [OWASP JWT Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)
- [Spring Boot Externalized Configuration](https://docs.spring.io/spring-boot/docs/current/reference/html/features.html#features.external-config)
- [12-Factor App: Config](https://12factor.net/config)

---

**Remember:** Secrets should be treated like passwords - never commit them, rotate regularly, and use strong random values.


# Security Guide for authservice

## 🔒 Secret Management

This document outlines how secrets are managed in this project to prevent accidental exposure to version control.

## ⚠️ Never Commit These Files

The following files contain or may contain sensitive information and should **NEVER** be committed to Git:

- `docker-compose.yml` (use `docker-compose.yml.example` instead)
- `.env` files
- Any file with actual passwords, API keys, or secrets
- Kubernetes secrets with real values (templates are OK)

## ✅ Safe Files (Templates/Examples)

These files are safe to commit as they contain only placeholders:

- `docker-compose.yml.example` - Template for docker-compose
- `application.properties.example` - Template for application config
- `k8s/secrets.yaml` - Template with placeholders
- `.env.template` or `.env.example` - Environment variable templates

## 🔐 How Secrets Are Managed

### 1. Application Configuration

**File:** `src/main/resources/application.properties`

Uses environment variables with safe defaults:
```properties
jwt.secret=${JWT_SECRET:mySecretKey1234567890123456789012345678901234567890}
spring.datasource.password=${DB_PASSWORD:pankajkataria}
```

**For Production:**
- Set environment variables: `JWT_SECRET`, `DB_PASSWORD`, etc.
- Never hardcode secrets in properties files

### 2. Docker Compose

**Template:** `docker-compose.yml.example`

**Local Development:**
1. Copy the example file:
   ```bash
   cp docker-compose.yml.example docker-compose.yml
   ```

2. Create a `.env` file (already in .gitignore):
   ```bash
   DB_USERNAME=your_username
   DB_PASSWORD=your_password
   JWT_SECRET=your_jwt_secret
   ```

3. Update `docker-compose.yml` to use environment variables:
   ```yaml
   POSTGRES_PASSWORD: ${DB_PASSWORD}
   JWT_SECRET: ${JWT_SECRET}
   ```

### 3. Kubernetes Secrets

**Template:** `k8s/secrets.yaml`

Contains only placeholders. Real secrets are created via:

```bash
# Database secret
kubectl create secret generic cloudsql-db-secret \
  -n authservice \
  --from-literal=DB_USERNAME=your_username \
  --from-literal=DB_PASSWORD=your_password

# JWT secret
kubectl create secret generic jwt-secret \
  -n authservice \
  --from-literal=JWT_SECRET=$(openssl rand -base64 32)
```

### 4. Google Cloud Secrets

For production, use Google Secret Manager:

```bash
# Store secrets in Secret Manager
echo -n "your-db-password" | gcloud secrets create DB_PASSWORD \
  --data-file=- \
  --replication-policy="automatic"

echo -n "your-jwt-secret" | gcloud secrets create JWT_SECRET \
  --data-file=- \
  --replication-policy="automatic"
```

Then use the Secret Manager CSI Driver (see `k8s/gcp-secret-provider.yaml`).

## 🛡️ Security Best Practices

### 1. Environment Variables

Always use environment variables for secrets:
- ✅ `jwt.secret=${JWT_SECRET:default}`
- ❌ `jwt.secret=hardcoded-secret-value`

### 2. Default Values

Use safe defaults for local development:
- ✅ `jwt.secret=${JWT_SECRET:dev-only-default-key}`
- ❌ `jwt.secret=${JWT_SECRET}` (no default = might fail)

### 3. Git Pre-Commit Checks

Before committing, check for:
```bash
# Check for hardcoded secrets
grep -r "password.*=" --include="*.yml" --include="*.yaml" --include="*.properties" | grep -v "example\|template\|REPLACE"

# Check for JWT secrets
grep -r "JWT_SECRET.*=" --include="*.yml" --include="*.yaml" | grep -v "example\|template\|REPLACE"
```

### 4. Secret Rotation

Regularly rotate secrets:
- Database passwords: Every 90 days
- JWT secrets: Every 30-60 days
- API keys: As needed

## 📋 Checklist Before Pushing to GitHub

- [ ] No hardcoded passwords in any files
- [ ] No API keys in code
- [ ] No JWT secrets in code
- [ ] `docker-compose.yml` is in `.gitignore` (if it contains secrets)
- [ ] All `.env` files are in `.gitignore`
- [ ] Only template/example files are committed
- [ ] Kubernetes secrets use placeholders only
- [ ] Application properties use environment variables

## 🚨 If Secrets Are Accidentally Committed

1. **Immediately rotate the exposed secrets**
2. **Remove from Git history:**
   ```bash
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch path/to/file" \
     --prune-empty --tag-name-filter cat -- --all
   ```
3. **Force push** (coordinate with team first!)
4. **Update all systems** with new secrets

## 📚 Additional Resources

- [GitHub Security Best Practices](https://docs.github.com/en/code-security)
- [OWASP Secret Management](https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_cryptographic_key)
- [Google Cloud Secret Manager](https://cloud.google.com/secret-manager/docs)


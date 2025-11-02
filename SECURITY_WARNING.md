# ⚠️ Security Warning - Credentials Exposed

## What Happened

### 1. Environment Template
The `env.template` file previously contained **real credentials** that were committed to GitHub:
- Kaggle Username: `pankajk14`
- Kaggle API Key: `b37edfe44aae06a99983ba4f8ff7c5a1`
- Database credentials

### 2. JWT Secret Key
The JWT secret key is **hardcoded in application.properties** files:
- `authservice/src/main/resources/application.properties`
- `sentiment-data-service/src/main/resources/application.properties`
- Secret: `mySecretKey1234567890123456789012345678901234567890`

**⚠️ Security Risk:** Anyone with repository access can:
- Generate valid JWT tokens
- Impersonate any user
- Access protected APIs

## ✅ Fixed
1. Environment credentials have been removed and replaced with placeholders
2. JWT secret now uses environment variable with fallback (updated)
3. Example property files created (`.example` files)

## 🔐 Immediate Actions Required

### 1. **Rotate Your Kaggle API Key** (COMPLETED - New key updated in .env)
The Kaggle API key that was exposed should be **revoked immediately**:

1. Go to: https://www.kaggle.com/settings
2. Click on **"API"** section
3. Click **"Revoke"** on the exposed API key
4. Generate a **new API key**
5. Update your local `.env` file with the new key

### 2. **Change JWT Secret Key (CRITICAL)**

**The current JWT secret is exposed in Git history.** You should:

1. **Generate a new strong JWT secret:**
   ```bash
   # Generate a secure random key (at least 32 characters)
   openssl rand -base64 32
   ```

2. **Set environment variable:**
   ```bash
   export JWT_SECRET=your-new-secret-key-here
   ```

3. **Update both services:**
   - Set `JWT_SECRET` environment variable before running services
   - Or update `application.properties` with the new secret (not recommended for production)

4. **Invalidate existing tokens:**
   - All existing JWT tokens will become invalid
   - Users will need to re-authenticate

### 3. **Check Git History**
Even though we've removed the credentials, they may still be in Git history. For sensitive repositories, consider:
- Using `git filter-branch` or `git filter-repo` to remove from history
- Or create a new repository and migrate code (if this is a private/public repo with sensitive data)

### 4. **Best Practices Going Forward**

✅ **DO:**
- Use `env.template` with placeholder values only
- Keep `.env` in `.gitignore` (already done ✓)
- Use environment variables in production
- Never commit credentials to Git

❌ **DON'T:**
- Commit real credentials to Git
- Put API keys in templates
- Share credentials in public repositories
- Store credentials in version control

## Current Status

- ✅ `.env` file is in `.gitignore`
- ✅ `env.template` now uses placeholders
- ✅ Kaggle API key rotated (new key in `.env`)
- ⚠️ JWT secret uses environment variable (but default still exposed in Git)
- ⚠️ **YOU NEED TO:**
  1. ✅ Rotate your Kaggle API key (DONE)
  2. ❌ **Generate new JWT secret and set JWT_SECRET environment variable**
  3. ❌ Consider cleaning Git history or making repo private if sensitive

## How to Set Up Locally

1. Copy the template:
   ```bash
   cp env.template .env
   ```

2. Edit `.env` with your **real credentials**:
   ```bash
   KAGGLE_USERNAME=your_actual_username
   KAGGLE_KEY=your_new_api_key
   ```

3. `.env` is already in `.gitignore`, so it won't be committed

---

**Important:** 
- If this repository is **public** or shared, consider ALL credentials (Kaggle API key, JWT secret) **compromised** and rotate them immediately.
- The JWT secret in Git history can be used to generate valid tokens - **change it immediately**.
- Use environment variables for all secrets in production.


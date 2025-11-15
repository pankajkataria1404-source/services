# Cloud SQL PostgreSQL Setup for sentiment-data-pipeline

## ✅ Current Configuration

The `sentiment-data-pipeline` service is **already configured** to use **Cloud SQL PostgreSQL** via Cloud SQL Proxy.

---

## 🔗 Cloud SQL Connection Details

### Cloud SQL Instance
- **Instance Name:** `authservice-postgres`
- **Connection Name:** `sylvan-octagon-477617-q3:asia-south2:authservice-postgres`
- **Region:** `asia-south2`
- **Database:** `sentiment_db` (shared with authservice)
- **Connection Method:** Cloud SQL Proxy (sidecar container)

### Connection Architecture

```
┌─────────────────────────────────────────┐
│  sentiment-data-pipeline Pod           │
│                                         │
│  ┌──────────────────────┐              │
│  │ sentiment-data-      │              │
│  │ pipeline container   │              │
│  │                      │              │
│  │ DB_HOST=127.0.0.1    │              │
│  │ DB_PORT=5432         │              │
│  └──────────┬───────────┘              │
│             │                           │
│             │ localhost:5432            │
│             │                           │
│  ┌──────────▼───────────┐              │
│  │ cloud-sql-proxy      │              │
│  │ (sidecar)             │              │
│  └──────────┬───────────┘              │
└─────────────┼───────────────────────────┘
              │
              │ Secure connection
              │
┌─────────────▼───────────────────────────┐
│  Cloud SQL PostgreSQL                  │
│  authservice-postgres                   │
│  Database: sentiment_db                │
└─────────────────────────────────────────┘
```

---

## 📋 Configuration Details

### Kubernetes Deployment

The deployment includes:

1. **Cloud SQL Proxy Sidecar Container:**
   ```yaml
   - name: cloud-sql-proxy
     image: gcr.io/cloudsql-docker/gce-proxy:1.33.2
     args:
       - "/cloud_sql_proxy"
       - "-instances=sylvan-octagon-477617-q3:asia-south2:authservice-postgres=tcp:0.0.0.0:5432"
   ```

2. **Database Environment Variables:**
   ```yaml
   - name: DB_HOST
     value: "127.0.0.1"  # Cloud SQL Proxy
   - name: DB_PORT
     value: "5432"
   - name: DB_NAME
     value: "sentiment_db"
   - name: DB_USERNAME
     valueFrom:
       secretKeyRef:
         name: cloudsql-db-secret
         key: DB_USERNAME
   - name: DB_PASSWORD
     valueFrom:
       secretKeyRef:
         name: cloudsql-db-secret
         key: DB_PASSWORD
   ```

3. **Service Account with Cloud SQL Access:**
   - Service Account: `sentiment-pipeline-sa`
   - Google Service Account: `sentiment-pipeline-gsa@sylvan-octagon-477617-q3.iam.gserviceaccount.com`
   - IAM Role: `roles/cloudsql.client`

---

## 🔐 Secrets Configuration

### Database Credentials Secret

```bash
kubectl get secret cloudsql-db-secret -n sentiment-pipeline -o yaml
```

**Secret contains:**
- `DB_USERNAME`: Database username
- `DB_PASSWORD`: Database password

### Create/Update Secret

```bash
kubectl create secret generic cloudsql-db-secret \
  -n sentiment-pipeline \
  --from-literal=DB_USERNAME=your_username \
  --from-literal=DB_PASSWORD=your_password \
  --dry-run=client -o yaml | kubectl apply -f -
```

---

## ✅ Verification

### Check Cloud SQL Proxy Logs

```bash
kubectl logs -n sentiment-pipeline \
  -l app=sentiment-data-pipeline \
  -c cloud-sql-proxy
```

**Expected output:**
```
Ready for new connections
```

### Test Database Connection

```bash
# From within the pod
kubectl exec -n sentiment-pipeline \
  -it deployment/sentiment-data-pipeline \
  -c sentiment-data-pipeline -- \
  python -c "
from database import engine
with engine.connect() as conn:
    print('✅ Database connection successful!')
    result = conn.execute('SELECT version();')
    print(result.fetchone())
"
```

### Check Database Tables

```bash
# Connect via Cloud SQL Proxy
kubectl port-forward -n sentiment-pipeline \
  deployment/sentiment-data-pipeline 5432:5432

# In another terminal
psql -h localhost -U pankajkataria -d sentiment_db -c "\dt"
```

---

## 🔧 Troubleshooting

### Issue: Connection Refused

**Symptoms:**
```
psycopg2.OperationalError: could not connect to server
```

**Solutions:**
1. Check Cloud SQL Proxy is running:
   ```bash
   kubectl get pods -n sentiment-pipeline -o wide
   kubectl logs -n sentiment-pipeline -l app=sentiment-data-pipeline -c cloud-sql-proxy
   ```

2. Verify Cloud SQL instance is running:
   ```bash
   gcloud sql instances describe authservice-postgres \
     --project=sylvan-octagon-477617-q3
   ```

3. Check service account permissions:
   ```bash
   gcloud projects get-iam-policy sylvan-octagon-477617-q3 \
     --flatten="bindings[].members" \
     --filter="bindings.members:serviceAccount:sentiment-pipeline-gsa@sylvan-octagon-477617-q3.iam.gserviceaccount.com"
   ```

### Issue: Authentication Failed

**Symptoms:**
```
psycopg2.OperationalError: password authentication failed
```

**Solutions:**
1. Verify database credentials:
   ```bash
   kubectl get secret cloudsql-db-secret -n sentiment-pipeline -o jsonpath='{.data.DB_USERNAME}' | base64 -d
   kubectl get secret cloudsql-db-secret -n sentiment-pipeline -o jsonpath='{.data.DB_PASSWORD}' | base64 -d
   ```

2. Test credentials directly:
   ```bash
   gcloud sql connect authservice-postgres \
     --user=pankajkataria \
     --database=sentiment_db
   ```

### Issue: Database Not Found

**Symptoms:**
```
psycopg2.OperationalError: database "sentiment_db" does not exist
```

**Solutions:**
1. Create database if missing:
   ```bash
   gcloud sql databases create sentiment_db \
     --instance=authservice-postgres \
     --project=sylvan-octagon-477617-q3
   ```

2. Verify database exists:
   ```bash
   gcloud sql databases list \
     --instance=authservice-postgres \
     --project=sylvan-octagon-477617-q3
   ```

---

## 📊 Database Connection String

The application constructs the connection string from environment variables:

```python
DATABASE_URL = f"postgresql://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
```

**Example:**
```
postgresql://pankajkataria:password@127.0.0.1:5432/sentiment_db
```

**Note:** `127.0.0.1:5432` connects to Cloud SQL Proxy, which securely forwards to Cloud SQL.

---

## 🔄 Migration from Local PostgreSQL

If you were using local PostgreSQL, the migration is already complete:

1. ✅ Cloud SQL Proxy configured
2. ✅ Environment variables set
3. ✅ Secrets created
4. ✅ Service account with permissions
5. ✅ Database connection via `127.0.0.1:5432`

**No code changes needed** - the application automatically uses Cloud SQL when environment variables are set.

---

## 📝 Summary

| Component | Status | Details |
|-----------|--------|---------|
| Cloud SQL Instance | ✅ Configured | `authservice-postgres` |
| Database | ✅ Configured | `sentiment_db` |
| Cloud SQL Proxy | ✅ Running | Sidecar container |
| Service Account | ✅ Configured | `sentiment-pipeline-gsa` |
| IAM Permissions | ✅ Granted | `roles/cloudsql.client` |
| Secrets | ✅ Created | `cloudsql-db-secret` |
| Connection | ✅ Working | Via `127.0.0.1:5432` |

---

## ✅ Conclusion

The `sentiment-data-pipeline` service is **fully configured** to use **Cloud SQL PostgreSQL**. The connection is secure, uses Workload Identity, and requires no additional configuration.

**Connection Flow:**
1. Application connects to `127.0.0.1:5432`
2. Cloud SQL Proxy intercepts connection
3. Proxy authenticates using Workload Identity
4. Proxy forwards to Cloud SQL instance
5. Database operations execute on Cloud SQL

**All database operations are automatically using Cloud SQL PostgreSQL!** ✅


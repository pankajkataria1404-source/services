# Cloud SQL PostgreSQL Connection Guide

## 📋 Connection Details

- **Instance Name:** `authservice-postgres`
- **Connection Name:** `sylvan-octagon-477617-q3:asia-south2:authservice-postgres`
- **Region:** `asia-south2`
- **Database:** `sentiment_db`
- **Username:** `pankajkataria`
- **Password:** `YOUR_PASSWORD` (set via environment variable or secret)

---

## 🔗 Connection Strings

### 1. PostgreSQL Connection String (via Cloud SQL Proxy)

```
postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db
```

### 2. JDBC URL (for Java/Spring Boot)

```
jdbc:postgresql://127.0.0.1:5432/sentiment_db
```

### 3. Python SQLAlchemy Connection String

```python
DATABASE_URL = "postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db"
```

---

## 🛠️ Setup Cloud SQL Proxy on Your Machine

### Step 1: Install Cloud SQL Proxy

**macOS:**
```bash
brew install cloud-sql-proxy
```

**Or download directly:**
```bash
curl -o cloud-sql-proxy https://storage.googleapis.com/cloud-sql-connectors/cloud-sql-proxy/v2.8.0/cloud-sql-proxy.darwin.arm64
chmod +x cloud-sql-proxy
sudo mv cloud-sql-proxy /usr/local/bin/
```

### Step 2: Authenticate

```bash
gcloud auth application-default login
```

### Step 3: Start Cloud SQL Proxy

```bash
cloud-sql-proxy sylvan-octagon-477617-q3:asia-south2:authservice-postgres \
  --port=5432
```

This will start the proxy and listen on `127.0.0.1:5432`.

### Step 4: Connect

In another terminal:

```bash
psql -h 127.0.0.1 -U pankajkataria -d sentiment_db
```

Or use the connection string:
```
postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db
```

---

## 📝 Quick Connection Commands

### Using psql

```bash
# Start Cloud SQL Proxy (in background)
cloud-sql-proxy sylvan-octagon-477617-q3:asia-south2:authservice-postgres \
  --port=5432 &

# Connect via psql
psql -h 127.0.0.1 -U pankajkataria -d sentiment_db
```

### Using pgAdmin or DBeaver

**Connection Settings:**
- **Host:** `127.0.0.1`
- **Port:** `5432`
- **Database:** `sentiment_db`
- **Username:** `pankajkataria`
- **Password:** `YOUR_PASSWORD` (set via environment variable or secret)

**Note:** Cloud SQL Proxy must be running before connecting.

---

## 🔧 Alternative: Direct Connection (if Public IP enabled)

If your Cloud SQL instance has a public IP:

```bash
# Get public IP
gcloud sql instances describe authservice-postgres \
  --project=sylvan-octagon-477617-q3 \
  --format="value(ipAddresses[0].ipAddress)"

# Connection string
postgresql://pankajkataria:YOUR_PASSWORD@<PUBLIC_IP>:5432/sentiment_db
```

**Note:** Direct connection requires:
1. Public IP enabled on Cloud SQL instance
2. Authorized network or IP whitelist configured
3. SSL connection (recommended)

---

## 🐍 Python Example

```python
import psycopg2

# Connection string
conn_string = "postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db"

# Connect
conn = psycopg2.connect(conn_string)
cursor = conn.cursor()

# Query
cursor.execute("SELECT COUNT(*) FROM energy_sentiments;")
result = cursor.fetchone()
print(f"Total records: {result[0]}")

conn.close()
```

---

## ☕ Java/Spring Boot Example

```properties
# application.properties
spring.datasource.url=jdbc:postgresql://127.0.0.1:5432/sentiment_db
spring.datasource.username=pankajkataria
spring.datasource.password=YOUR_PASSWORD
spring.datasource.driver-class-name=org.postgresql.Driver
```

---

## 🔐 Security Notes

1. **Cloud SQL Proxy (Recommended):**
   - Encrypted connection
   - No public IP needed
   - Uses IAM authentication
   - Most secure option

2. **Direct Connection:**
   - Requires public IP
   - Must configure authorized networks
   - Should use SSL

3. **Password:**
   - Password: Set via environment variable or secret manager
   - Consider changing for production
   - Store in environment variables or secret manager

---

## ✅ Quick Start

```bash
# 1. Install Cloud SQL Proxy
brew install cloud-sql-proxy

# 2. Authenticate
gcloud auth application-default login

# 3. Start proxy (in background)
cloud-sql-proxy sylvan-octagon-477617-q3:asia-south2:authservice-postgres \
  --port=5432 &

# 4. Connect
psql -h 127.0.0.1 -U pankajkataria -d sentiment_db
```

---

## 📋 Connection String Summary

**PostgreSQL Connection String:**
```
postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db
```

**JDBC URL:**
```
jdbc:postgresql://127.0.0.1:5432/sentiment_db
```

**psql Command:**
```bash
psql -h 127.0.0.1 -U pankajkataria -d sentiment_db
```

---

**Note:** Make sure Cloud SQL Proxy is running before connecting!


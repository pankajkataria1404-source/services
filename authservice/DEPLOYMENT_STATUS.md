# Deployment Status - Google Cloud Resources

## ✅ Successfully Created Resources

### 1. Artifact Registry Repository
- **Name:** `sentiment-repo`
- **Location:** `asia-south2`
- **Format:** Docker
- **Status:** ✅ Created

### 2. Cloud SQL PostgreSQL Instance
- **Instance Name:** `authservice-postgres`
- **Database Version:** PostgreSQL 15
- **Region:** `asia-south2-b`
- **Tier:** `db-f1-micro`
- **Public IP:** `34.131.155.84`
- **Status:** ✅ Running

### 3. Cloud SQL Database
- **Database Name:** `sentiment_db`
- **Instance:** `authservice-postgres`
- **Status:** ✅ Created

### 4. Cloud SQL User
- **Username:** `pankajkataria`
- **Instance:** `authservice-postgres`
- **Status:** ✅ Created

### 5. GKE Cluster
- **Cluster Name:** `authservice-cluster`
- **Location:** `asia-south2`
- **Machine Type:** `e2-small`
- **Number of Nodes:** 3
- **Kubernetes Version:** `1.33.5-gke.1201000`
- **Workload Identity:** ✅ Enabled
- **Status:** ✅ Running

### 6. Google Service Account
- **Name:** `authservice-gsa`
- **Email:** `authservice-gsa@sylvan-octagon-477617-q3.iam.gserviceaccount.com`
- **Role:** `roles/cloudsql.client`
- **Status:** ✅ Created and configured

### 7. Kubernetes Resources
- **Namespace:** `authservice` ✅ Created
- **Service Account:** `authservice-sa` ✅ Created
- **Workload Identity Binding:** ✅ Configured
- **Secrets:**
  - `cloudsql-db-secret` ✅ Created
  - `jwt-secret` ✅ Created

## 📋 Configuration Summary

### Project Details
- **Project ID:** `sylvan-octagon-477617-q3`
- **Region:** `asia-south2`
- **Cluster:** `authservice-cluster`

### Cloud SQL Connection
- **Connection Name:** `sylvan-octagon-477617-q3:asia-south2:authservice-postgres`
- **Database:** `sentiment_db`
- **Username:** `pankajkataria`
- **Password:** `YOUR_PASSWORD` (set via secret manager) ⚠️ **Change this in production!**

### Artifact Registry
- **Repository:** `asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo`
- **Image Path:** `asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest`

## 🚀 Next Steps

### Option 1: Deploy Using Cloud Build (CI/CD)

```bash
cd authservice
gcloud builds submit --config=cloudbuild.yaml
```

### Option 2: Manual Deployment

```bash
# Build and push Docker image
cd authservice
docker build -t asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest .
docker push asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest

# Apply Kubernetes manifests
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Check deployment status
kubectl get pods -n authservice
kubectl get svc -n authservice
```

### Option 3: Using Deployment Script

```bash
cd authservice
PROJECT_ID=sylvan-octagon-477617-q3 ./deploy.sh
```

## 🔍 Verify Deployment

```bash
# Check pods
kubectl get pods -n authservice

# Check services
kubectl get svc -n authservice

# Get external IP
kubectl get svc authservice -n authservice -o jsonpath='{.status.loadBalancer.ingress[0].ip}'

# Test health endpoint
curl http://<EXTERNAL_IP>/api/health
```

## ⚠️ Important Notes

1. **Database Password:** Set via secret manager. **Change this immediately** for production use:
   ```bash
   gcloud sql users set-password pankajkataria \
     --instance=authservice-postgres \
     --password=YOUR_SECURE_PASSWORD
   
   # Update Kubernetes secret
   kubectl create secret generic cloudsql-db-secret \
     -n authservice \
     --from-literal=DB_USERNAME=pankajkataria \
     --from-literal=DB_PASSWORD=YOUR_SECURE_PASSWORD \
     --dry-run=client -o yaml | kubectl apply -f -
   ```

2. **JWT Secret:** A secure JWT secret has been generated and stored in Kubernetes secrets. You can retrieve it with:
   ```bash
   kubectl get secret jwt-secret -n authservice -o jsonpath='{.data.JWT_SECRET}' | base64 -d
   ```

3. **Docker Authentication:** Configure Docker to authenticate with Artifact Registry:
   ```bash
   gcloud auth configure-docker asia-south2-docker.pkg.dev
   ```

4. **Cloud Build Permissions:** Ensure Cloud Build service account has necessary permissions:
   ```bash
   export CLOUD_BUILD_SA=$(gcloud projects describe sylvan-octagon-477617-q3 --format="value(projectNumber)")@cloudbuild.gserviceaccount.com
   
   gcloud projects add-iam-policy-binding sylvan-octagon-477617-q3 \
     --member="serviceAccount:$CLOUD_BUILD_SA" \
     --role="roles/artifactregistry.writer"
   
   gcloud projects add-iam-policy-binding sylvan-octagon-477617-q3 \
     --member="serviceAccount:$CLOUD_BUILD_SA" \
     --role="roles/container.developer"
   ```

## 📊 Resource URLs

- **GKE Cluster Console:** https://console.cloud.google.com/kubernetes/workload_/gcloud/asia-south2/authservice-cluster?project=sylvan-octagon-477617-q3
- **Cloud SQL Console:** https://console.cloud.google.com/sql/instances/authservice-postgres?project=sylvan-octagon-477617-q3
- **Artifact Registry:** https://console.cloud.google.com/artifacts/docker/sylvan-octagon-477617-q3/asia-south2/sentiment-repo?project=sylvan-octagon-477617-q3

## 🔧 Troubleshooting

If you encounter issues:

1. **Check pod logs:**
   ```bash
   kubectl logs -n authservice -l app=authservice
   kubectl logs -n authservice -l app=authservice -c cloud-sql-proxy
   ```

2. **Check pod status:**
   ```bash
   kubectl describe pod -n authservice -l app=authservice
   ```

3. **Verify secrets:**
   ```bash
   kubectl get secrets -n authservice
   kubectl describe secret cloudsql-db-secret -n authservice
   ```

4. **Test database connection:**
   ```bash
   kubectl exec -n authservice -it deployment/authservice -c authservice -- \
     sh -c 'echo "SELECT 1;" | psql -h 127.0.0.1 -U $DB_USERNAME -d $DB_NAME'
   ```


# Next Steps for GKE Deployment

## ✅ Completed
- Project ID (`sylvan-octagon-477617-q3`) configured in all files
- Kubernetes manifests created
- Cloud Build pipeline configured
- Deployment scripts ready

## 🔧 Required Configuration Updates

### 1. Update Cloud SQL Connection String

**File:** `k8s/authservice_deployment.yaml` (line 76)

Replace `REGION` and `INSTANCE_NAME` with your actual values:

```yaml
- "-instances=sylvan-octagon-477617-q3:asia-south2:YOUR_INSTANCE_NAME=tcp:0.0.0.0:5432"
```

**Example:**
```yaml
- "-instances=sylvan-octagon-477617-q3:asia-south2:authservice-postgres=tcp:0.0.0.0:5432"
```

### 2. Update Cloud Build Configuration

**File:** `cloudbuild.yaml`

Update these substitutions to match your environment:

```yaml
substitutions:
  _REGION: asia-south2                      # Your Artifact Registry region
  _REPOSITORY: sentiment-repo                # Artifact Registry repository
  _IMAGE_NAME: authservice                   # Image name
  _CLUSTER: authservice-cluster              # Your GKE cluster name
  _CLUSTER_LOCATION: asia-south2             # Your GKE cluster location
  _K8S_NAMESPACE: authservice                # Kubernetes namespace (change from "sentiment")
```

## 🚀 Deployment Steps

### Step 1: Create GCP Resources (if not exists)

```bash
export PROJECT_ID="sylvan-octagon-477617-q3"
export REGION="asia-south2"
export CLUSTER_NAME="authservice-cluster"
export INSTANCE_NAME="authservice-postgres"

# 1. Create Artifact Registry repository
gcloud artifacts repositories create sentiment-repo \
  --repository-format=docker \
  --location=$REGION \
  --description="Docker repository for sentiment services"

# 2. Create Cloud SQL PostgreSQL instance
gcloud sql instances create $INSTANCE_NAME \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=$REGION \
  --root-password=CHANGE_THIS_PASSWORD

# 3. Create database
gcloud sql databases create sentiment_db --instance=$INSTANCE_NAME

# 4. Create database user
gcloud sql users create pankajkataria \
  --instance=$INSTANCE_NAME \
  --password=CHANGE_THIS_PASSWORD

# 5. Get connection name
export CONNECTION_NAME=$(gcloud sql instances describe $INSTANCE_NAME \
  --format="value(connectionName)")
echo "Connection name: $CONNECTION_NAME"
```

### Step 2: Create GKE Cluster

```bash
# Enable required APIs
gcloud services enable container.googleapis.com
gcloud services enable sqladmin.googleapis.com

# Create GKE cluster
gcloud container clusters create $CLUSTER_NAME \
  --region=$REGION \
  --num-nodes=2 \
  --machine-type=e2-medium \
  --enable-autoscaling \
  --min-nodes=1 \
  --max-nodes=3 \
  --enable-autorepair \
  --enable-autoupgrade \
  --workload-pool=$PROJECT_ID.svc.id.goog

# Get cluster credentials
gcloud container clusters get-credentials $CLUSTER_NAME --region=$REGION
```

### Step 3: Set Up Workload Identity

```bash
# Create Google Service Account
gcloud iam service-accounts create authservice-gsa \
  --display-name="Auth Service GSA" \
  --project=$PROJECT_ID

# Grant Cloud SQL Client role
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:authservice-gsa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/cloudsql.client"

# Apply Kubernetes Service Account
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml

# Bind Kubernetes SA to Google SA
gcloud iam service-accounts add-iam-policy-binding \
  authservice-gsa@$PROJECT_ID.iam.gserviceaccount.com \
  --role roles/iam.workloadIdentityUser \
  --member "serviceAccount:$PROJECT_ID.svc.id.goog[authservice/authservice-sa]"
```

### Step 4: Create Kubernetes Secrets

```bash
# Create database secret
kubectl create secret generic cloudsql-db-secret \
  -n authservice \
  --from-literal=DB_USERNAME=pankajkataria \
  --from-literal=DB_PASSWORD=YOUR_DB_PASSWORD

# Generate and create JWT secret
export JWT_SECRET=$(openssl rand -base64 32)
kubectl create secret generic jwt-secret \
  -n authservice \
  --from-literal=JWT_SECRET=$JWT_SECRET

# Verify secrets
kubectl get secrets -n authservice
```

### Step 5: Update Deployment Files

1. **Update `k8s/authservice_deployment.yaml`:**
   - Replace `REGION` with `asia-south2` (or your region)
   - Replace `INSTANCE_NAME` with your Cloud SQL instance name

2. **Update `cloudbuild.yaml`:**
   - Set `_REGION` to `asia-south2`
   - Set `_CLUSTER_LOCATION` to `asia-south2`
   - Set `_CLUSTER` to your cluster name
   - Set `_K8S_NAMESPACE` to `authservice`

### Step 6: Deploy to GKE

**Option A: Manual Deployment**

```bash
# Apply all manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Check status
kubectl get pods -n authservice
kubectl get svc -n authservice
```

**Option B: Using Deployment Script**

```bash
cd authservice
PROJECT_ID=sylvan-octagon-477617-q3 ./deploy.sh
```

**Option C: Using Cloud Build (CI/CD)**

```bash
cd authservice
gcloud builds submit --config=cloudbuild.yaml
```

### Step 7: Verify Deployment

```bash
# Check pods
kubectl get pods -n authservice -w

# Check services
kubectl get svc -n authservice

# Get external IP
export EXTERNAL_IP=$(kubectl get svc authservice -n authservice \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "External IP: $EXTERNAL_IP"

# Test health endpoint
curl http://$EXTERNAL_IP/api/health

# Test registration
curl -X POST http://$EXTERNAL_IP/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "Test123456!"
  }'
```

## 📋 Quick Checklist

- [ ] Update Cloud SQL connection string in `authservice_deployment.yaml`
- [ ] Update `cloudbuild.yaml` substitutions (region, cluster, namespace)
- [ ] Create Artifact Registry repository
- [ ] Create Cloud SQL PostgreSQL instance
- [ ] Create GKE cluster
- [ ] Set up Workload Identity
- [ ] Create Kubernetes secrets
- [ ] Deploy to GKE
- [ ] Verify deployment and test APIs

## 🔍 Troubleshooting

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
   kubectl describe secret jwt-secret -n authservice
   ```

4. **Test database connection:**
   ```bash
   kubectl exec -n authservice -it deployment/authservice -c authservice -- \
     sh -c 'echo "SELECT 1;" | psql -h 127.0.0.1 -U $DB_USERNAME -d $DB_NAME'
   ```

## 📚 Additional Resources

- See `GKE_DEPLOYMENT.md` for detailed deployment guide
- See `k8s/README.md` for Kubernetes manifest details


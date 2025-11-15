# GKE Deployment Guide for authservice with PostgreSQL

This guide provides step-by-step instructions to deploy `authservice` to Google Kubernetes Engine (GKE) with Cloud SQL PostgreSQL via CI/CD.

## Prerequisites

1. **Google Cloud Project** with billing enabled
2. **gcloud CLI** installed and authenticated
3. **kubectl** installed
4. **Docker** installed (for local testing)
5. **Cloud Build API** enabled
6. **GKE API** enabled
7. **Cloud SQL Admin API** enabled
8. **Artifact Registry API** enabled

## Step 1: Set Up GCP Project

```bash
# Set your project ID
export PROJECT_ID="sylvan-octagon-477617-q3"
export REGION="asia-south2"  # or your preferred region
export CLUSTER_NAME="authservice-cluster"
export NAMESPACE="authservice"

# Set the project
gcloud config set project $PROJECT_ID
```

## Step 2: Create Artifact Registry Repository

```bash
# Create Docker repository in Artifact Registry
gcloud artifacts repositories create sentiment-repo \
  --repository-format=docker \
  --location=$REGION \
  --description="Docker repository for sentiment services"

# Configure Docker authentication
gcloud auth configure-docker $REGION-docker.pkg.dev
```

## Step 3: Create Cloud SQL PostgreSQL Instance

```bash
# Create Cloud SQL instance
gcloud sql instances create authservice-postgres \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=$REGION \
  --root-password=CHANGE_THIS_PASSWORD

# Create database
gcloud sql databases create sentiment_db --instance=authservice-postgres

# Create database user
gcloud sql users create pankajkataria \
  --instance=authservice-postgres \
  --password=CHANGE_THIS_PASSWORD

# Get connection name (needed for Cloud SQL Proxy)
export INSTANCE_CONNECTION_NAME=$(gcloud sql instances describe authservice-postgres \
  --format="value(connectionName)")
echo "Connection name: $INSTANCE_CONNECTION_NAME"
```

## Step 4: Create GKE Cluster

```bash
# Enable required APIs
gcloud services enable container.googleapis.com
gcloud services enable sqladmin.googleapis.com

# Create GKE cluster with Workload Identity enabled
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

## Step 5: Set Up Workload Identity for Cloud SQL Access

```bash
# Create Google Service Account for the application
gcloud iam service-accounts create authservice-gsa \
  --display-name="Auth Service GSA" \
  --project=$PROJECT_ID

# Grant Cloud SQL Client role
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:authservice-gsa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/cloudsql.client"

# Create Kubernetes Service Account
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml

# Bind Kubernetes SA to Google SA
gcloud iam service-accounts add-iam-policy-binding \
  authservice-gsa@$PROJECT_ID.iam.gserviceaccount.com \
  --role roles/iam.workloadIdentityUser \
  --member "serviceAccount:$PROJECT_ID.svc.id.goog[$NAMESPACE/authservice-sa]"
```

## Step 6: Create Kubernetes Secrets

```bash
# Create database secret
kubectl create secret generic cloudsql-db-secret \
  -n $NAMESPACE \
  --from-literal=DB_USERNAME=pankajkataria \
  --from-literal=DB_PASSWORD=YOUR_DB_PASSWORD

# Generate JWT secret (256-bit minimum)
export JWT_SECRET=$(openssl rand -base64 32)
kubectl create secret generic jwt-secret \
  -n $NAMESPACE \
  --from-literal=JWT_SECRET=$JWT_SECRET

# Verify secrets
kubectl get secrets -n $NAMESPACE
```

## Step 7: Update Deployment Files

Update the following files with your actual values:

### `k8s/authservice_deployment.yaml`
- Replace `REGION` with your region (e.g., `asia-south2`)
- Replace `INSTANCE_NAME` with your Cloud SQL instance name (e.g., `authservice-postgres`)

Example:
```yaml
- "-instances=sylvan-octagon-477617-q3:asia-south2:authservice-postgres=tcp:0.0.0.0:5432"
```

### `k8s/service-account.yaml`
- Project ID is already set to `sylvan-octagon-477617-q3`

## Step 8: Deploy to GKE

### Option A: Manual Deployment

```bash
# Apply all manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Check deployment status
kubectl get pods -n $NAMESPACE
kubectl get services -n $NAMESPACE
kubectl logs -n $NAMESPACE -l app=authservice
```

### Option B: CI/CD via Cloud Build

1. **Grant Cloud Build Permissions:**

```bash
# Get Cloud Build service account
export CLOUD_BUILD_SA=$(gcloud projects describe $PROJECT_ID \
  --format="value(projectNumber)")@cloudbuild.gserviceaccount.com

# Grant necessary roles
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CLOUD_BUILD_SA" \
  --role="roles/artifactregistry.writer"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CLOUD_BUILD_SA" \
  --role="roles/container.developer"

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$CLOUD_BUILD_SA" \
  --role="roles/cloudsql.client"
```

2. **Update `cloudbuild.yaml` substitutions:**

Edit `cloudbuild.yaml` and update:
- `_REGION`: Your region (e.g., `asia-south2`)
- `_REPOSITORY`: `sentiment-repo`
- `_CLUSTER`: Your cluster name
- `_CLUSTER_LOCATION`: Your region
- `_K8S_NAMESPACE`: `authservice`

3. **Connect Cloud Build to GitHub (optional):**

```bash
# Connect repository
gcloud builds triggers create github \
  --name="authservice-deploy" \
  --repo-name="services" \
  --repo-owner="pankajkataria1404-source" \
  --branch-pattern="^main$" \
  --build-config="authservice/cloudbuild.yaml" \
  --directory="authservice"
```

4. **Manual Cloud Build Trigger:**

```bash
cd authservice
gcloud builds submit --config=cloudbuild.yaml
```

## Step 9: Verify Deployment

```bash
# Check pods
kubectl get pods -n $NAMESPACE -w

# Check services
kubectl get svc -n $NAMESPACE

# Get external IP
export EXTERNAL_IP=$(kubectl get svc authservice -n $NAMESPACE \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "External IP: $EXTERNAL_IP"

# Test health endpoint
curl http://$EXTERNAL_IP/api/health

# Test registration endpoint
curl -X POST http://$EXTERNAL_IP/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "Test123456!"
  }'
```

## Step 10: Set Up Ingress (Optional)

If you want to use a domain name and HTTPS:

```bash
# Install NGINX Ingress Controller
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml

# Create ingress resource
kubectl apply -f k8s/ingress.yaml
```

## Troubleshooting

### Pods not starting

```bash
# Check pod logs
kubectl logs -n $NAMESPACE -l app=authservice --tail=100

# Check pod events
kubectl describe pod -n $NAMESPACE -l app=authservice

# Check Cloud SQL Proxy logs
kubectl logs -n $NAMESPACE -l app=authservice -c cloud-sql-proxy
```

### Database connection issues

```bash
# Verify Cloud SQL instance is running
gcloud sql instances describe authservice-postgres

# Check Cloud SQL Proxy connection
kubectl exec -n $NAMESPACE -it deployment/authservice -c cloud-sql-proxy -- \
  /cloud_sql_proxy --version

# Test database connection from pod
kubectl exec -n $NAMESPACE -it deployment/authservice -c authservice -- \
  sh -c 'echo "SELECT 1;" | psql -h 127.0.0.1 -U pankajkataria -d sentiment_db'
```

### Secret issues

```bash
# List secrets
kubectl get secrets -n $NAMESPACE

# Verify secret contents (base64 encoded)
kubectl get secret cloudsql-db-secret -n $NAMESPACE -o yaml
kubectl get secret jwt-secret -n $NAMESPACE -o yaml
```

## Cleanup

```bash
# Delete deployment
kubectl delete -f k8s/ --ignore-not-found=true

# Delete cluster (WARNING: This deletes everything)
gcloud container clusters delete $CLUSTER_NAME --region=$REGION

# Delete Cloud SQL instance (WARNING: This deletes all data)
gcloud sql instances delete authservice-postgres

# Delete Artifact Registry repository
gcloud artifacts repositories delete sentiment-repo --location=$REGION
```

## Security Best Practices

1. **Never commit secrets to Git** - Use Secret Manager or Kubernetes secrets
2. **Use Workload Identity** - Avoid service account keys
3. **Enable private IP** - Use private IP for Cloud SQL if possible
4. **Use SSL/TLS** - Enable SSL for database connections
5. **Rotate secrets regularly** - Update JWT secrets and database passwords periodically
6. **Limit network access** - Use authorized networks for Cloud SQL
7. **Enable audit logging** - Monitor access to sensitive resources

## Additional Resources

- [GKE Documentation](https://cloud.google.com/kubernetes-engine/docs)
- [Cloud SQL for PostgreSQL](https://cloud.google.com/sql/docs/postgres)
- [Workload Identity](https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity)
- [Cloud Build Documentation](https://cloud.google.com/build/docs)


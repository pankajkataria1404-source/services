# GKE Deployment Guide for sentiment-data-pipeline

This guide provides step-by-step instructions to deploy `sentiment-data-pipeline` to Google Kubernetes Engine (GKE) with Cloud SQL PostgreSQL via CI/CD.

## Prerequisites

1. **Google Cloud Project** with billing enabled
2. **gcloud CLI** installed and authenticated
3. **kubectl** installed
4. **GKE cluster** already created (we'll use `authservice-cluster`)
5. **Cloud SQL PostgreSQL** instance already created (we'll use `authservice-postgres`)
6. **Artifact Registry** repository already created (`sentiment-repo`)

## ✅ Already Configured

- ✅ GKE cluster: `authservice-cluster` (region: `asia-south2`)
- ✅ Cloud SQL instance: `authservice-postgres`
- ✅ Database: `sentiment_db` (shared with authservice)
- ✅ Artifact Registry: `sentiment-repo` (region: `asia-south2`)
- ✅ Google Service Account: `sentiment-pipeline-gsa`
- ✅ Workload Identity: Configured

## Step 1: Create Kubernetes Secrets

```bash
# Database secret (using existing secret from authservice namespace)
kubectl get secret cloudsql-db-secret -n authservice -o yaml | \
  sed 's/namespace: authservice/namespace: sentiment-pipeline/' | \
  kubectl apply -f -

# Or create new one
kubectl create secret generic cloudsql-db-secret \
  -n sentiment-pipeline \
  --from-literal=DB_USERNAME=pankajkataria \
  --from-literal=DB_PASSWORD=YOUR_PASSWORD

# Kaggle API secret
kubectl create secret generic kaggle-secret \
  -n sentiment-pipeline \
  --from-literal=KAGGLE_USERNAME=pankajkataria1404 \
  --from-literal=KAGGLE_KEY=YOUR_KAGGLE_API_KEY

# Verify secrets
kubectl get secrets -n sentiment-pipeline
```

## Step 2: Deploy to GKE

### Option A: Using Cloud Build (CI/CD) - Recommended

```bash
cd sentiment-data-pipeline
gcloud builds submit --config=cloudbuild.yaml
```

### Option B: Manual Deployment

```bash
# Build and push Docker image
cd sentiment-data-pipeline
docker build -t asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/sentiment-data-pipeline:latest .
docker push asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/sentiment-data-pipeline:latest

# Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
kubectl apply -f k8s/sentiment-pipeline_deployment.yaml
kubectl apply -f k8s/sentiment-pipeline_service.yaml

# Check status
kubectl get pods -n sentiment-pipeline
kubectl get svc -n sentiment-pipeline
```

## Step 3: Verify Deployment

```bash
# Check pods
kubectl get pods -n sentiment-pipeline

# Check services
kubectl get svc -n sentiment-pipeline

# Get external IP
EXTERNAL_IP=$(kubectl get svc sentiment-data-pipeline -n sentiment-pipeline \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "External IP: $EXTERNAL_IP"

# Test health endpoint
curl http://$EXTERNAL_IP/api/health

# Test pipeline run
curl -X POST http://$EXTERNAL_IP/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limit_records": 100,
    "perform_sentiment_analysis": true
  }'
```

## Configuration

### Environment Variables

The deployment uses the following environment variables:

- `DB_HOST`: `127.0.0.1` (Cloud SQL Proxy)
- `DB_PORT`: `5432`
- `DB_NAME`: `sentiment_db`
- `DB_USERNAME`: From `cloudsql-db-secret`
- `DB_PASSWORD`: From `cloudsql-db-secret`
- `KAGGLE_USERNAME`: From `kaggle-secret`
- `KAGGLE_KEY`: From `kaggle-secret`
- `SCHEDULED_PIPELINE_ENABLED`: `True`
- `USE_ML_MODEL`: `True`
- `SENTIMENT_ANALYSIS_METHOD`: `distilbert`

### Cloud SQL Connection

The deployment uses Cloud SQL Proxy as a sidecar container:
- **Connection:** `sylvan-octagon-477617-q3:asia-south2:authservice-postgres`
- **Database:** `sentiment_db` (shared with authservice)

## Troubleshooting

### Pods not starting

```bash
# Check pod logs
kubectl logs -n sentiment-pipeline -l app=sentiment-data-pipeline
kubectl logs -n sentiment-pipeline -l app=sentiment-data-pipeline -c cloud-sql-proxy

# Check pod events
kubectl describe pod -n sentiment-pipeline -l app=sentiment-data-pipeline
```

### Database connection issues

```bash
# Test database connection from pod
kubectl exec -n sentiment-pipeline -it deployment/sentiment-data-pipeline -c sentiment-data-pipeline -- \
  python -c "from sqlalchemy import create_engine; engine = create_engine('postgresql://pankajkataria:YOUR_PASSWORD@127.0.0.1:5432/sentiment_db'); print(engine.connect())"
```

### Secret issues

```bash
# List secrets
kubectl get secrets -n sentiment-pipeline

# Verify secret contents
kubectl describe secret cloudsql-db-secret -n sentiment-pipeline
kubectl describe secret kaggle-secret -n sentiment-pipeline
```

## API Endpoints

Once deployed, the service will be available at:

- **Health:** `GET /api/health`
- **Run Pipeline:** `POST /api/pipeline/run`
- **Get Sentiments:** `GET /api/sentiments`
- **Get Statistics:** `GET /api/statistics`
- **Get Pipeline Runs:** `GET /api/pipeline/runs`

## Resources

- **CPU Request:** 200m
- **CPU Limit:** 1000m
- **Memory Request:** 512Mi
- **Memory Limit:** 2Gi
- **Replicas:** 2

## Next Steps

1. Deploy using Cloud Build
2. Verify all endpoints are working
3. Test pipeline execution
4. Monitor scheduled pipeline runs


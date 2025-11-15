# GKE Deployment Guide for sentiment-data-service

This guide provides step-by-step instructions to deploy `sentiment-data-service` to Google Kubernetes Engine (GKE) with Cloud SQL PostgreSQL via CI/CD.

## Prerequisites

1. **Google Cloud Project** with billing enabled
2. **gcloud CLI** installed and authenticated
3. **kubectl** installed
4. **GKE cluster** already created (`authservice-cluster`)
5. **Cloud SQL PostgreSQL** instance already created (`authservice-postgres`)
6. **Artifact Registry** repository already created (`sentiment-repo`)

## ✅ Already Configured

- ✅ GKE cluster: `authservice-cluster` (region: `asia-south2`)
- ✅ Cloud SQL instance: `authservice-postgres`
- ✅ Database: `sentiment_db` (shared with other services)
- ✅ Artifact Registry: `sentiment-repo` (region: `asia-south2`)
- ✅ Google Service Account: `sentiment-data-service-gsa`
- ✅ Workload Identity: Configured

## Step 1: Create Kubernetes Secrets

```bash
# Database secret
kubectl create secret generic cloudsql-db-secret \
  -n sentiment-data-service \
  --from-literal=DB_USERNAME=pankajkataria \
  --from-literal=DB_PASSWORD=YOUR_PASSWORD

# JWT secret
kubectl create secret generic jwt-secret \
  -n sentiment-data-service \
  --from-literal=JWT_SECRET=mySuperSecureSecretKeyForJWTSigning123456789012345678901234567890

# Verify secrets
kubectl get secrets -n sentiment-data-service
```

## Step 2: Deploy to GKE

### Option A: Using Cloud Build (CI/CD) - Recommended

```bash
cd sentiment-data-service
gcloud builds submit --config=cloudbuild.yaml
```

### Option B: Manual Deployment

```bash
# Build and push Docker image
cd sentiment-data-service
docker build -t asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/sentiment-data-service:latest .
docker push asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/sentiment-data-service:latest

# Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/service-account.yaml
kubectl apply -f k8s/sentiment-data-service_deployment.yaml
kubectl apply -f k8s/sentiment-data-service_service.yaml

# Check status
kubectl get pods -n sentiment-data-service
kubectl get svc -n sentiment-data-service
```

## Step 3: Verify Deployment

```bash
# Check pods
kubectl get pods -n sentiment-data-service

# Check services
kubectl get svc -n sentiment-data-service

# Get external IP
EXTERNAL_IP=$(kubectl get svc sentiment-data-service -n sentiment-data-service \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "External IP: $EXTERNAL_IP"

# Test health endpoint
curl http://$EXTERNAL_IP/api/health

# Test API (requires JWT token)
curl -X GET http://$EXTERNAL_IP/api/sentiments \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Configuration

### Environment Variables

The deployment uses the following environment variables:

- `SPRING_PROFILES_ACTIVE`: `prod`
- `SERVER_PORT`: `8082`
- `SPRING_DATASOURCE_URL`: `jdbc:postgresql://127.0.0.1:5432/sentiment_db`
- `SPRING_DATASOURCE_USERNAME`: From `cloudsql-db-secret`
- `SPRING_DATASOURCE_PASSWORD`: From `cloudsql-db-secret`
- `JWT_SECRET`: From `jwt-secret`
- `PIPELINE_SCHEDULED_ENABLED`: `true`
- `PIPELINE_SCHEDULED_CRON`: `0 0/30 * * * *`

### Cloud SQL Connection

The deployment uses Cloud SQL Proxy as a sidecar container:
- **Connection:** `sylvan-octagon-477617-q3:asia-south2:authservice-postgres`
- **Database:** `sentiment_db` (shared with other services)

## Troubleshooting

### Pods not starting

```bash
# Check pod logs
kubectl logs -n sentiment-data-service -l app=sentiment-data-service
kubectl logs -n sentiment-data-service -l app=sentiment-data-service -c cloud-sql-proxy

# Check pod events
kubectl describe pod -n sentiment-data-service -l app=sentiment-data-service
```

### Database connection issues

```bash
# Test database connection from pod
kubectl exec -n sentiment-data-service -it deployment/sentiment-data-service -- \
  java -cp /app/app.jar org.springframework.boot.loader.JarLauncher \
  --spring.datasource.url=jdbc:postgresql://127.0.0.1:5432/sentiment_db \
  --spring.datasource.username=pankajkataria \
  --spring.datasource.password=YOUR_PASSWORD
```

### Secret issues

```bash
# List secrets
kubectl get secrets -n sentiment-data-service

# Verify secret contents
kubectl describe secret cloudsql-db-secret -n sentiment-data-service
kubectl describe secret jwt-secret -n sentiment-data-service
```

## API Endpoints

Once deployed, the service will be available at:

- **Health:** `GET /api/health`
- **Get Sentiments:** `GET /api/sentiments` (requires JWT)
- **Get Statistics:** `GET /api/statistics` (requires JWT)
- **Run Pipeline:** `POST /api/pipeline/run` (requires JWT)

## Resources

- **CPU Request:** 100m
- **CPU Limit:** 500m
- **Memory Request:** 256Mi
- **Memory Limit:** 512Mi
- **Replicas:** 1

## Next Steps

1. Deploy using Cloud Build
2. Verify all endpoints are working
3. Test with JWT authentication
4. Monitor scheduled pipeline runs


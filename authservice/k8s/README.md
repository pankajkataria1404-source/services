# Kubernetes Manifests for authservice

This directory contains all Kubernetes manifests needed to deploy `authservice` to GKE with PostgreSQL (Cloud SQL).

## Files Overview

### Core Deployment Files

1. **`namespace.yaml`** - Creates the `authservice` namespace
2. **`service-account.yaml`** - Service account with Workload Identity for Cloud SQL access
3. **`authservice_deployment.yaml`** - Main deployment with Cloud SQL Proxy sidecar
4. **`authservice_service.yaml`** - LoadBalancer service to expose the application
5. **`secrets.yaml`** - Template for Kubernetes secrets (DO NOT commit real secrets!)

### Optional Files

6. **`ingress.yaml`** - Ingress configuration for domain-based routing (optional)
7. **`gcp-secret-provider.yaml`** - Secret Manager CSI Driver configuration (alternative to manual secrets)

## Quick Start

### Prerequisites

1. GKE cluster created
2. Cloud SQL PostgreSQL instance created
3. Artifact Registry repository created
4. Secrets created in Kubernetes

### Manual Deployment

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

### Using Deployment Script

```bash
cd authservice
PROJECT_ID=sylvan-octagon-477617-q3 ./deploy.sh
```

### Using Cloud Build (CI/CD)

```bash
cd authservice
gcloud builds submit --config=cloudbuild.yaml
```

## Important Configuration

### Before Deployment

1. **Update `authservice_deployment.yaml`:**
   - Project ID is set to `sylvan-octagon-477617-q3`
   - Replace `REGION` with your region (e.g., `asia-south2`)
   - Replace `INSTANCE_NAME` with your Cloud SQL instance name

2. **Update `service-account.yaml`:**
   - Project ID is set to `sylvan-octagon-477617-q3`

3. **Create Secrets:**
   ```bash
   kubectl create secret generic cloudsql-db-secret \
     -n authservice \
     --from-literal=DB_USERNAME=your_username \
     --from-literal=DB_PASSWORD=your_password
   
   kubectl create secret generic jwt-secret \
     -n authservice \
     --from-literal=JWT_SECRET=$(openssl rand -base64 32)
   ```

## Cloud SQL Connection

The deployment uses Cloud SQL Proxy as a sidecar container. The connection string format is:
```
sylvan-octagon-477617-q3:REGION:INSTANCE_NAME=tcp:0.0.0.0:5432
```

Example:
```
sylvan-octagon-477617-q3:asia-south2:authservice-postgres=tcp:0.0.0.0:5432
```

## Environment Variables

The deployment uses the following environment variables (from secrets or config):

- `DB_HOST`: `127.0.0.1` (Cloud SQL Proxy)
- `DB_PORT`: `5432`
- `DB_NAME`: `sentiment_db`
- `DB_USERNAME`: From `cloudsql-db-secret`
- `DB_PASSWORD`: From `cloudsql-db-secret`
- `JWT_SECRET`: From `jwt-secret`

## Health Checks

The deployment uses `/api/health` endpoint for:
- **Readiness Probe**: Checks if the app is ready to receive traffic
- **Liveness Probe**: Checks if the app is still running

## Troubleshooting

### Check Pod Logs
```bash
kubectl logs -n authservice -l app=authservice
kubectl logs -n authservice -l app=authservice -c cloud-sql-proxy
```

### Check Pod Status
```bash
kubectl describe pod -n authservice -l app=authservice
```

### Check Service
```bash
kubectl get svc -n authservice
kubectl describe svc authservice -n authservice
```

### Test Database Connection
```bash
kubectl exec -n authservice -it deployment/authservice -c authservice -- \
  sh -c 'echo "SELECT 1;" | psql -h 127.0.0.1 -U $DB_USERNAME -d $DB_NAME'
```

## Security Notes

1. **Never commit secrets to Git** - Use Kubernetes secrets or Secret Manager
2. **Use Workload Identity** - Avoid service account keys
3. **Enable private IP** - Use private IP for Cloud SQL if possible
4. **Rotate secrets regularly** - Update JWT and database passwords periodically

## See Also

- [GKE_DEPLOYMENT.md](../GKE_DEPLOYMENT.md) - Complete deployment guide
- [cloudbuild.yaml](../cloudbuild.yaml) - CI/CD pipeline configuration


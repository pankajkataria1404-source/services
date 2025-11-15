# Deployment Methods Comparison

## Overview

There are three ways to deploy `authservice` to GKE. Each has different use cases, advantages, and trade-offs.

---

## Method 1: Cloud Build (CI/CD) ⭐ **RECOMMENDED**

### What It Does
Cloud Build is Google's fully managed CI/CD service. It automatically:
1. Builds your Spring Boot application with Maven
2. Creates a Docker image
3. Pushes the image to Artifact Registry
4. Deploys to GKE using Kubernetes manifests
5. Updates the deployment with the new image

### Command
```bash
cd authservice
gcloud builds submit --config=cloudbuild.yaml
```

### How It Works
```
┌─────────────┐
│ Source Code │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  Cloud Build    │
│  (Managed CI/CD) │
└──────┬──────────┘
       │
       ├─► Maven Build (JAR)
       ├─► Docker Build (Image)
       ├─► Push to Artifact Registry
       └─► Deploy to GKE
```

### Advantages ✅
- **Fully Automated**: No manual steps required
- **Reproducible**: Same process every time
- **Scalable**: Can handle multiple builds simultaneously
- **Integrated**: Works seamlessly with GCP services
- **Versioned**: Uses commit SHA for image tags
- **No Local Dependencies**: Doesn't require Docker/Maven locally
- **CI/CD Ready**: Can be triggered by Git pushes
- **Managed**: Google handles infrastructure and scaling
- **Logging**: All build logs stored in Cloud Logging
- **Cost Effective**: Pay only for build time

### Disadvantages ❌
- **Requires Internet**: Needs connection to GCP
- **First Build Slower**: Initial setup takes a bit longer
- **Less Control**: Can't easily debug intermediate steps

### Best For
- **Production deployments**
- **Team environments** (consistent process)
- **Automated deployments** (GitHub triggers)
- **When you want hands-off deployment**

### Example Workflow
```bash
# Make code changes
git commit -m "Update auth service"
git push origin main

# Deploy (or set up automatic trigger)
gcloud builds submit --config=cloudbuild.yaml

# Cloud Build automatically:
# 1. Builds the app
# 2. Creates Docker image
# 3. Pushes to registry
# 4. Deploys to GKE
```

---

## Method 2: Manual Deployment

### What It Does
You manually execute each step:
1. Build Docker image locally
2. Push to Artifact Registry
3. Apply Kubernetes manifests
4. Update deployment

### Commands
```bash
cd authservice

# Step 1: Build Docker image
docker build -t asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest .

# Step 2: Push to Artifact Registry
docker push asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest

# Step 3: Apply Kubernetes manifests
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Step 4: Check status
kubectl get pods -n authservice
kubectl get svc -n authservice
```

### How It Works
```
┌─────────────┐
│ Your Machine │
└──────┬──────┘
       │
       ├─► docker build (local)
       ├─► docker push (to GCP)
       └─► kubectl apply (to GKE)
```

### Advantages ✅
- **Full Control**: You see and control every step
- **Easy Debugging**: Can inspect each step
- **Fast Iteration**: Good for development/testing
- **No Wait Time**: Immediate feedback
- **Learning**: Understands what happens at each step

### Disadvantages ❌
- **Manual Steps**: Easy to forget or skip steps
- **Error Prone**: Human mistakes possible
- **Requires Local Tools**: Need Docker, kubectl installed
- **Not Reproducible**: Different developers might do it differently
- **Time Consuming**: Multiple commands to run
- **No Automation**: Can't trigger from Git

### Best For
- **Development/Testing**: Quick local testing
- **Learning**: Understanding the deployment process
- **One-off Deployments**: When you need full control
- **Debugging**: When something goes wrong

### Prerequisites
- Docker installed and running
- `gcloud` CLI configured
- `kubectl` installed
- Docker authenticated with Artifact Registry

---

## Method 3: Deployment Script (`deploy.sh`)

### What It Does
A bash script that automates the manual process:
1. Builds Docker image
2. Pushes to Artifact Registry
3. Gets GKE credentials
4. Applies Kubernetes manifests
5. Updates deployment
6. Shows status

### Command
```bash
cd authservice
PROJECT_ID=sylvan-octagon-477617-q3 ./deploy.sh
```

### How It Works
```
┌─────────────┐
│ deploy.sh   │
│ (Bash Script)│
└──────┬──────┘
       │
       ├─► docker build
       ├─► docker push
       ├─► kubectl apply
       └─► Status check
```

### Advantages ✅
- **Automated**: Single command does everything
- **Local Control**: Runs on your machine
- **Customizable**: Easy to modify script
- **Fast**: No Cloud Build overhead
- **Good for Development**: Quick iteration
- **Shows Progress**: Colored output, status updates

### Disadvantages ❌
- **Requires Local Tools**: Docker, kubectl, gcloud needed
- **Local Machine Dependent**: Different results on different machines
- **No Versioning**: Uses `:latest` tag (not ideal for production)
- **Manual Trigger**: Still need to run script manually
- **No CI/CD Integration**: Can't trigger from Git

### Best For
- **Development**: Quick local deployments
- **Testing**: Fast iteration cycles
- **When Cloud Build is Overkill**: Simple deployments
- **Learning**: Understanding the process with automation

### Script Features
- ✅ Color-coded output
- ✅ Error handling
- ✅ Status checks
- ✅ External IP detection
- ✅ Configuration validation

---

## Comparison Table

| Feature | Cloud Build | Manual | Script |
|---------|------------|--------|--------|
| **Automation** | ⭐⭐⭐ Fully automated | ⭐ Manual steps | ⭐⭐ Semi-automated |
| **Speed** | ⭐⭐ Medium (5-10 min) | ⭐⭐⭐ Fast (2-5 min) | ⭐⭐⭐ Fast (2-5 min) |
| **Reproducibility** | ⭐⭐⭐ High | ⭐ Low | ⭐⭐ Medium |
| **CI/CD Ready** | ⭐⭐⭐ Yes | ❌ No | ❌ No |
| **Local Tools Needed** | ❌ No | ✅ Yes | ✅ Yes |
| **Cost** | ⭐⭐ Pay per build | ⭐ Free (local) | ⭐ Free (local) |
| **Learning Curve** | ⭐ Easy | ⭐⭐ Medium | ⭐ Easy |
| **Production Ready** | ⭐⭐⭐ Yes | ⭐ No | ⭐⭐ Maybe |
| **Debugging** | ⭐⭐ Cloud logs | ⭐⭐⭐ Full control | ⭐⭐ Script output |
| **Versioning** | ⭐⭐⭐ Commit SHA | ⭐ Manual | ⭐ Latest tag |

---

## My Recommendation: **Cloud Build (Method 1)** ⭐

### Why Cloud Build?

1. **Production Ready**: Designed for production deployments
2. **Consistent**: Same process every time, no human error
3. **Scalable**: Can handle team deployments
4. **Future Proof**: Easy to add GitHub triggers, automated testing
5. **Managed Service**: Google handles infrastructure
6. **Best Practices**: Follows CI/CD best practices
7. **Versioning**: Uses commit SHA for proper image tagging

### When to Use Each Method

#### Use Cloud Build When:
- ✅ Deploying to production
- ✅ Working in a team
- ✅ Want automated deployments
- ✅ Need reproducible builds
- ✅ Don't have Docker locally

#### Use Manual Deployment When:
- ✅ Learning how deployment works
- ✅ Debugging issues
- ✅ Quick local testing
- ✅ Need full control over each step

#### Use Script When:
- ✅ Quick development iterations
- ✅ Want automation but local control
- ✅ Testing changes frequently
- ✅ Don't need CI/CD integration

---

## Quick Start Guide

### For First-Time Deployment (Recommended: Cloud Build)

```bash
cd authservice

# Deploy using Cloud Build
gcloud builds submit --config=cloudbuild.yaml

# This will:
# 1. Build your app
# 2. Create Docker image
# 3. Push to Artifact Registry
# 4. Deploy to GKE
# 5. Show you the status
```

### For Quick Testing (Use Script)

```bash
cd authservice

# Make sure Docker is running
docker ps

# Run deployment script
PROJECT_ID=sylvan-octagon-477617-q3 ./deploy.sh
```

### For Learning (Use Manual)

```bash
cd authservice

# Build image
docker build -t asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest .

# Push image
docker push asia-south2-docker.pkg.dev/sylvan-octagon-477617-q3/sentiment-repo/authservice:latest

# Deploy
kubectl apply -f k8s/authservice_deployment.yaml
kubectl apply -f k8s/authservice_service.yaml

# Check status
kubectl get pods -n authservice
```

---

## Next Steps After Deployment

Regardless of which method you use, verify the deployment:

```bash
# Check pods
kubectl get pods -n authservice

# Check services
kubectl get svc -n authservice

# Get external IP
EXTERNAL_IP=$(kubectl get svc authservice -n authservice \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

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

---

## Summary

**For your first deployment, I recommend Cloud Build** because:
1. It's already configured and ready
2. It's the most reliable and production-ready
3. It follows best practices
4. It's easy to set up automated triggers later

You can always use the script or manual method for quick testing during development!


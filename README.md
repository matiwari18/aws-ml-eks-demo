## ML demo on Kubernetes (local now, EKS later)

This repo contains a minimal demo ML inference app and infra to deploy it to Kubernetes:

- **App**: FastAPI service that trains a small scikit-learn Iris classifier on startup and exposes `POST /predict`.
- **Deploy**: Helm chart deploys the app as a Kubernetes Deployment + Service.
- **Infra (later)**: Terraform creates **VPC + EKS + managed node group + ECR repo**.

### Prerequisites

- `kubectl`
- `helm`
- `docker`

### Local deploy (minikube)

Start minikube and point Docker at it (so the cluster can run your locally-built image without pushing anywhere):

```bash
minikube start
eval "$(minikube -p minikube docker-env)"
```

Build the image (inside minikube’s Docker):

```bash
docker build -t ml-demo:local .
```

Install via Helm (use the local image):

```bash
helm upgrade --install ml-demo deploy/helm/ml-demo \
  --set image.repository="ml-demo" \
  --set image.tag="local" \
  --set image.pullPolicy="IfNotPresent" \
  --set service.type="ClusterIP"
```

Access it locally:

```bash
kubectl port-forward svc/ml-demo 8080:80
curl -s "http://127.0.0.1:8080/healthz"
curl -s "http://127.0.0.1:8080/predict" \
  -H 'content-type: application/json' \
  -d '{"features":[5.1,3.5,1.4,0.2]}'
```

### Build/package with GitHub Actions

Workflow: `.github/workflows/ci.yml`

- **Docker image**: builds on PRs; on pushes to `main` it publishes to **GHCR** as `ghcr.io/<owner>/<repo>:latest` and `:sha-...`.
- **Helm chart**: runs `helm lint` and packages `deploy/helm/ml-demo` as a downloadable workflow artifact.

To use the published GHCR image in a cluster later:

```bash
helm upgrade --install ml-demo deploy/helm/ml-demo \
  --set image.repository="ghcr.io/<owner>/<repo>" \
  --set image.tag="latest"
```

### EKS deploy (later)

Prereqs:

- AWS account + credentials configured (e.g. `AWS_PROFILE`)
- `terraform` (1.5+ recommended)
- `aws` CLI

Provision EKS + ECR:

```bash
cd infra/terraform
terraform init
terraform apply
```

Configure kubeconfig:

```bash
aws eks update-kubeconfig --region "$(terraform output -raw region)" --name "$(terraform output -raw cluster_name)"
kubectl get nodes
```

Build/push to ECR and deploy with `service.type=LoadBalancer` (see previous commits/README history, or tell me and I’ll re-add the exact commands for EKS).

### Cleanup

```bash
cd infra/terraform
terraform destroy
```


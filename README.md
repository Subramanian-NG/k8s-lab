# Kubernetes Lab For Docker Developers

This lab starts with a tiny API and moves it from Docker to Kubernetes.

The point is to see why each Kubernetes object exists:

- `Deployment`: keeps API Pods running and handles scaling/rollouts.
- `Service`: gives stable networking to temporary Pods.
- `ConfigMap`: injects non-secret configuration.
- `Secret`: injects sensitive configuration.
- `livenessProbe`: restarts a broken container.
- `readinessProbe`: controls whether a Pod receives traffic.

## 1. Run The App Directly

```powershell
cd k8s-lab
$env:APP_VERSION="local-v1"
python app.py
```

In another terminal:

```powershell
curl.exe http://localhost:8080/
curl.exe http://localhost:8080/health
curl.exe http://localhost:8080/ready
curl.exe http://localhost:8080/count
```

## 2. Run With Docker

```powershell
cd k8s-lab
docker build -t k8s-lab-api:v1 .
docker run --rm -p 8080:8080 -e APP_VERSION=docker-v1 k8s-lab-api:v1
```

In another terminal:

```powershell
curl.exe http://localhost:8080/
```

## 3. Run With Docker Compose

```powershell
cd k8s-lab
docker compose up --build
```

Then:

```powershell
curl.exe http://localhost:8080/
```

## 4. Deploy To Kubernetes

Use Docker Desktop Kubernetes, Minikube, or Kind.

Confirm `kubectl` is pointing at the expected cluster:

```powershell
kubectl config current-context
kubectl get nodes
```

First build the image:

```powershell
cd k8s-lab
docker build -t k8s-lab-api:v1 .
```

If you use Docker Desktop Kubernetes, the cluster can usually see this local image.

Apply the manifests:

```powershell
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secret.yaml
kubectl apply -f k8s/03-deployment.yaml
kubectl apply -f k8s/04-service.yaml
kubectl get deployments
kubectl get pods
kubectl get services
```

Open the app through the NodePort Service:

```powershell
curl.exe http://localhost:30080/
curl.exe http://localhost:30080/secret
```

If Docker Desktop does not expose the NodePort on `localhost`, use `kubectl port-forward`:

```powershell
kubectl port-forward service/k8s-lab-api 8081:80
```

Then call:

```powershell
curl.exe http://localhost:8081/
curl.exe http://localhost:8081/secret
```

## 5. Watch Self-Healing

```powershell
kubectl get pods
kubectl delete pod <one-pod-name>
kubectl get pods -w
```

You should see Kubernetes create a replacement Pod because the Deployment wants `replicas: 2`.

## 6. Scale The App

```powershell
kubectl scale deployment k8s-lab-api --replicas=4
kubectl get pods
```

This is Kubernetes managing multiple copies of your container.

## 7. See Logs And Debug

```powershell
kubectl logs deployment/k8s-lab-api
kubectl describe deployment k8s-lab-api
kubectl describe pod <pod-name>
kubectl exec -it <pod-name> -- sh
```

To inspect config values inside a running container:

```powershell
kubectl exec <pod-name> -- printenv APP_VERSION
kubectl exec <pod-name> -- printenv SECRET_MESSAGE
```

## 8. Update Config And Restart

If you update `APP_VERSION` in `k8s/01-configmap.yaml`, apply it:

```powershell
kubectl apply -f k8s/01-configmap.yaml
```

Environment variables are read when the container starts, so restart the Deployment:

```powershell
kubectl rollout restart deployment k8s-lab-api
kubectl rollout status deployment k8s-lab-api
```

## 9. Clean Up

```powershell
kubectl delete -f k8s/
```

## Mental Model

With Docker, you start a container.

With Kubernetes, you declare desired state:

> Run 2 healthy copies of this API, inject this config, expose it through a stable Service, and restart or replace anything that fails.

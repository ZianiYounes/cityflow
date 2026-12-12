# CityFlow sur Kubernetes (cours 3)

Démontre le **service discovery** et les **health checks** vus en cours.

- **Service discovery** : chaque microservice est un `Service` Kubernetes. Les autres
  l'atteignent par son **nom DNS interne** (`http://fleet.cityflow.svc.cluster.local:8000`),
  jamais par une IP codée en dur. Le `Service` route automatiquement vers les Pods prêts.
- **Health checks** : `livenessProbe` (le process répond-il ? `/health/live`) et
  `readinessProbe` (la base est-elle joignable ? `/health/ready`). Un Pod qui échoue
  à sa readiness est retiré du `Service` et ne reçoit plus de trafic.
- **Scale out** : `HorizontalPodAutoscaler` ajoute des Pods `trips` pendant les pics.

## Déployer (avec un cluster local type minikube / kind)
```bash
# construire les images depuis les Dockerfile des services, puis :
kubectl apply -f k8s/cityflow.yaml
kubectl get pods -n cityflow
kubectl get svc  -n cityflow
```

Les endpoints `/health/live` et `/health/ready` existent sur auth, trips et fleet.

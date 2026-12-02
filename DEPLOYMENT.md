# Despliegue de credit_scoring

`josmar_services` es la fuente canónica del microservicio. El repositorio Git, el código, los modelos y la configuración de Cloud Run viven aquí.

## Construir y publicar la imagen

```powershell
gcloud builds submit --config cloudbuild.credit-scoring.yaml .
```

## Actualizar Cloud Run

```powershell
gcloud run deploy credit-scoring `
  --image us-central1-docker.pkg.dev/primeros-pasos-478000/cloud-run-source-deploy/credit-scoring:latest `
  --region us-central1 `
  --no-allow-unauthenticated `
  --memory 1Gi --cpu 1 --timeout 60 --max 3 --min 0 --port 8080
```

El gateway sigue siendo la única entrada pública. `credit-scoring` permanece privado y el gateway lo invoca con un token de identidad de Cloud Run.

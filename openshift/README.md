# OpenShift Deployment

This folder contains the minimal OpenShift assets for deploying the Streamlit app into:

- project: `rts-genai-rag-apps-dev`
- app/image/build name: `rts-genai-rag-apps-dev`
- database secret: `rts-genai-rag-apps-dev-pguser-rts-genai-rag-apps-dev-sa`

The deployment uses:

- an in-project `ImageStream`
- a `Binary` `BuildConfig` so you can deploy directly from this local workspace
- a `Deployment`, `Service`, and `Route`
- a `ConfigMap` for Streamlit and runtime settings

The app does not yet depend on PostgreSQL for core request handling, so the first deployment stays simple and serves the bundled curated corpus from the image. The existing PostgreSQL secret is still injected and read at runtime so the next phase can move retrieval or metadata into the database without changing the deployment contract.

## Login

```bash
oc login --token=<TOKEN> --server=https://api.cloud.rt.nyu.edu:6443
oc project rts-genai-rag-apps-dev
```

## First Deploy

Recommended:

```bash
./deploy.sh
```

Manual equivalent:

```bash
oc apply -f openshift/configmap.yaml
oc apply -f openshift/imagestream.yaml
oc apply -f openshift/buildconfig.yaml
oc start-build rts-genai-rag-apps-dev --from-dir=. --follow
oc apply -f openshift/service.yaml
oc apply -f openshift/route.yaml
oc apply -f openshift/deployment.yaml
oc rollout restart deployment/rts-genai-rag-apps-dev
oc rollout status deployment/rts-genai-rag-apps-dev
```

## Smoke Test

```bash
ROUTE_HOST="$(oc get route rts-genai-rag-apps-dev -o jsonpath='{.spec.host}')"
echo "https://${ROUTE_HOST}/"
curl -k "https://${ROUTE_HOST}/_stcore/health"
```

## PostgreSQL Secret Usage

The deployment injects the existing secret with `envFrom`, so keys from:

- `rts-genai-rag-apps-dev-pguser-rts-genai-rag-apps-dev-sa`

become environment variables in the container.

The runtime config loader looks for either the common operator-style lowercase keys or the standard PostgreSQL-style uppercase aliases, including:

- `uri` or `DATABASE_URL`
- `host` or `PGHOST`
- `port` or `PGPORT`
- `dbname` or `PGDATABASE`
- `user` or `PGUSER`
- `password` or `PGPASSWORD`

The expected database name for this environment is:

- `rts-genai-rag-apps-dev`

That value is also set in the config map as `APP_DB_NAME` so the app can verify or reuse it later.

## pgvector Later

`pgvector` can be added in a later phase for embedding storage and vector similarity search inside the existing PostgreSQL cluster. This first deployment does not depend on it; the app remains file-backed so we can get a clean, working release in place first.


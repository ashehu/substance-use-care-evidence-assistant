# OpenShift Runbook

This app is deployed to:

- project: `rts-genai-rag-apps-dev`
- deployment: `rts-genai-rag-apps-dev`
- service: `rts-genai-rag-apps-dev`
- route: `rts-genai-rag-apps-dev`

Public URL:

- [https://rts-genai-rag-apps-dev-rts-genai-rag-apps-dev.apps.cloud.rt.nyu.edu](https://rts-genai-rag-apps-dev-rts-genai-rag-apps-dev.apps.cloud.rt.nyu.edu)

## 1) Login

```bash
oc login --token=<TOKEN> --server=https://api.cloud.rt.nyu.edu:6443
oc project rts-genai-rag-apps-dev
```

## 2) Standard deploy

From the project workspace:

```bash
cd "/Users/as5547/Desktop/Curated AI-Assisted Clinical Evidence Translation Tool  "
./deploy.sh
```

The deploy script:

- verifies the PostgreSQL secret exists
- starts a binary build from the local workspace
- waits for build completion
- applies the deployment
- restarts the rollout
- applies the service and route

## 3) Health checks

Public health endpoint:

```bash
curl -I https://rts-genai-rag-apps-dev-rts-genai-rag-apps-dev.apps.cloud.rt.nyu.edu/_stcore/health
```

Cluster checks:

```bash
oc get deployment rts-genai-rag-apps-dev
oc get pods -l app=rts-genai-rag-apps-dev
oc get svc rts-genai-rag-apps-dev
oc get route rts-genai-rag-apps-dev
oc logs deployment/rts-genai-rag-apps-dev --tail=200
```

## 4) Restart

```bash
oc rollout restart deployment/rts-genai-rag-apps-dev
oc rollout status deployment/rts-genai-rag-apps-dev
```

## 5) Roll back

```bash
oc rollout history deployment/rts-genai-rag-apps-dev
oc rollout undo deployment/rts-genai-rag-apps-dev
oc rollout status deployment/rts-genai-rag-apps-dev
```

## 6) If the public route is down

Check:

```bash
oc get svc rts-genai-rag-apps-dev
oc get route rts-genai-rag-apps-dev
```

Re-apply if needed:

```bash
oc apply -f openshift/service.yaml
oc apply -f openshift/route.yaml
```

## 7) If you need internal-only access

```bash
oc port-forward deployment/rts-genai-rag-apps-dev 8501:8501
```

Then open:

- [http://127.0.0.1:8501](http://127.0.0.1:8501)

## 8) Database secret

The app reads PostgreSQL connection settings from:

- `rts-genai-rag-apps-dev-pguser-rts-genai-rag-apps-dev-sa`

Expected database name:

- `rts-genai-rag-apps-dev`

For this first deployment, the app still serves the bundled corpus from the container image. PostgreSQL is wired in for the next phase, but it is not required for current question-answering behavior.

## 9) Next hardening steps

- Add a tiny `/api/health` wrapper if the team prefers an app-owned endpoint instead of Streamlit's `/_stcore/health`
- Add a persistent version label or build stamp in the UI/sidebar
- Move evidence chunks and retrieval metadata into PostgreSQL
- Add `pgvector` when ready for database-backed similarity search


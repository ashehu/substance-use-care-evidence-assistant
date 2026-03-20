#!/usr/bin/env bash
set -euo pipefail

PROJECT="${1:-${OS_PROJECT:-rts-genai-rag-apps-dev}}"
APP_NAME="${2:-${OS_APP_NAME:-rts-genai-rag-apps-dev}}"
DB_SECRET="${3:-${OS_DB_SECRET:-rts-genai-rag-apps-dev-pguser-rts-genai-rag-apps-dev-sa}}"
TIMEOUT="${4:-${OS_TIMEOUT:-600s}}"

cleanup_build_configmaps() {
  local prefix_regex names
  prefix_regex="^configmap/${APP_NAME}-[0-9]+-(ca|global-ca|sys-config)$"
  names="$(oc -n "${PROJECT}" get configmaps -o name 2>/dev/null | grep -E "${prefix_regex}" || true)"
  if [[ -z "${names}" ]]; then
    return 0
  fi
  echo "[preflight] Removing stale build configmaps to free quota..."
  printf '%s\n' "${names}" | xargs -r oc -n "${PROJECT}" delete >/dev/null
}

if ! command -v oc >/dev/null 2>&1; then
  echo "ERROR: oc CLI is not installed."
  echo "Install with: brew install openshift-cli"
  exit 1
fi

if ! oc whoami >/dev/null 2>&1; then
  echo "ERROR: Not logged in to OpenShift."
  echo "Run: oc login --token=<TOKEN> --server=https://api.cloud.rt.nyu.edu:6443"
  exit 1
fi

echo "Project: ${PROJECT}"
echo "App: ${APP_NAME}"
echo "Database secret: ${DB_SECRET}"
echo "Timeout: ${TIMEOUT}"

oc project "${PROJECT}" >/dev/null
cleanup_build_configmaps

if ! oc get secret "${DB_SECRET}" >/dev/null 2>&1; then
  echo "ERROR: Expected database secret not found: ${DB_SECRET}"
  exit 1
fi

echo
echo "[1/5] Applying config and build resources..."
oc apply -f openshift/configmap.yaml
oc apply -f openshift/imagestream.yaml
oc apply -f openshift/buildconfig.yaml

echo
echo "[2/5] Starting binary build from current workspace..."
BUILD_REF="$(oc start-build "${APP_NAME}" --from-dir=. -o name)"
BUILD_NAME="${BUILD_REF##*/}"
oc logs -f "build/${BUILD_NAME}" || true

if ! oc wait --for=condition=Complete "build/${BUILD_NAME}" --timeout="${TIMEOUT}" >/dev/null 2>&1; then
  PHASE="$(oc get "build/${BUILD_NAME}" -o jsonpath='{.status.phase}' 2>/dev/null || true)"
  echo "ERROR: Build did not complete. Phase=${PHASE:-unknown}"
  oc describe "build/${BUILD_NAME}" || true
  exit 1
fi

echo
echo "[3/5] Applying deployment..."
oc apply -f openshift/deployment.yaml

echo
echo "[4/6] Restarting deployment to pick up the latest image..."
oc rollout restart "deployment/${APP_NAME}"

echo
echo "[5/6] Waiting for rollout..."
oc rollout status "deployment/${APP_NAME}" --timeout="${TIMEOUT}"

echo
echo "[6/6] Applying service and route..."
ROUTE_WARNING=""
if ! oc apply -f openshift/service.yaml; then
  ROUTE_WARNING="Service creation failed. The app deployment is running, but external access is blocked until service quota is available."
fi

if [[ -z "${ROUTE_WARNING}" ]]; then
  if ! oc apply -f openshift/route.yaml; then
    ROUTE_WARNING="Route creation failed. The app deployment is running, but external route exposure is not configured."
  fi
fi

ROUTE_HOST="$(oc get route "${APP_NAME}" -o jsonpath='{.spec.host}' 2>/dev/null || true)"

echo
echo "Deploy complete."
if [[ -n "${ROUTE_HOST}" ]]; then
  echo "App: https://${ROUTE_HOST}/"
  echo "Health: https://${ROUTE_HOST}/_stcore/health"
elif [[ -n "${ROUTE_WARNING}" ]]; then
  echo "WARNING: ${ROUTE_WARNING}"
  echo "You can still test internally with:"
  echo "  oc port-forward deployment/${APP_NAME} 8501:8501 -n ${PROJECT}"
else
  echo "Route not found. Check: oc get route -n ${PROJECT}"
fi

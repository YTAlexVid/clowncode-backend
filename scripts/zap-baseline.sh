#!/usr/bin/env bash
# Passive ZAP Baseline for the local Compose frontend only.
set -euo pipefail

backend=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
project="${SECURITY_COMPOSE_PROJECT:-clowncode-security-check}"
compose=(docker compose -p "$project" --env-file "$backend/deploy/.env" -f "$backend/deploy/docker-compose.yml")
frontend=$("${compose[@]}" ps -q frontend)
[[ -n "$frontend" ]] || { echo "Start the local Compose frontend first" >&2; exit 1; }
network=$(docker inspect --format '{{range $name, $value := .NetworkSettings.Networks}}{{$name}}{{end}}' "$frontend")
[[ -n "$network" ]] || exit 1

scratch=$(mktemp -d)
container=''
cleanup() {
  if [[ -n "$container" ]]; then docker rm -fv "$container" >/dev/null 2>&1 || true; fi
  rm -r "$scratch"
}
trap cleanup EXIT
container=$(docker create --network "$network" --user 0:0 -v /zap/wrk "${ZAP_IMAGE:-ghcr.io/zaproxy/zaproxy:stable}"   zap-baseline.py -t http://frontend -r zap-baseline.html)
status=0
docker start -a "$container" || status=$?
docker cp "$container:/zap/wrk/zap-baseline.html" "$scratch/zap-baseline.html"
cp "$scratch/zap-baseline.html" "$backend/docs/security/zap-baseline.html"
exit "$status"

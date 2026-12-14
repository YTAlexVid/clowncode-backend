#!/usr/bin/env bash
# Assumes sibling backend/frontend clones and backend/deploy/.env.
set -euo pipefail

backend=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
frontend=$(cd "$backend/../frontend" && pwd)
export WEB_PORT="${WEB_PORT:-18080}"
export MAILHOG_UI_PORT="${MAILHOG_UI_PORT:-18025}"
project="${SECURITY_COMPOSE_PROJECT:-clowncode-security-check}"
compose=(docker compose -p "$project" --env-file "$backend/deploy/.env" -f "$backend/deploy/docker-compose.yml" -f "$backend/deploy/security-tests.yml")
trivy_image="${TRIVY_IMAGE:-aquasec/trivy:0.69.0}"
gitleaks_image="${GITLEAKS_IMAGE:-zricethezav/gitleaks:v8.24.2}"

"${compose[@]}" up --build -d --wait db backend frontend
failed=0
run_check() {
  "$@" || failed=1
}

run_check "${compose[@]}" --profile test run --rm --no-deps access-tests
run_check docker run --rm -v "$backend:/repo:ro" python:3.12-slim sh -ec   'python -m pip install --quiet pip-audit && python -m pip_audit -r /repo/requirements.txt'
run_check docker run --rm -v "$frontend:/repo:ro" -w /repo node:22-alpine npm audit --audit-level=high

for service in backend frontend db; do
  container=$("${compose[@]}" ps -q "$service")
  image=$(docker inspect --format '{{.Config.Image}}' "$container")
  run_check docker run --rm -v /var/run/docker.sock:/var/run/docker.sock "$trivy_image"     image --severity HIGH,CRITICAL --exit-code 1 "$image"
done

for repo in "$backend" "$frontend"; do
  if [[ $(git -C "$repo" rev-parse --is-shallow-repository) == true ]]; then
    echo "Full Git history is required for Gitleaks in $repo" >&2
    failed=1
    continue
  fi
  git -C "$repo" rev-list --count HEAD
  run_check docker run --rm -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo -v "$repo:/repo:ro" "$gitleaks_image" git --redact --gitleaks-ignore-path /repo /repo
done

exit "$failed"

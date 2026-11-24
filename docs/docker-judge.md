# Python judge

The Docker judge executes configured stdin/stdout test cases in one ephemeral container per test.
The image `python:3.12-alpine` must be pulled beforehand; set `JUDGE_IMAGE` to use a different
pre-provisioned image. Containers have no network, a read-only filesystem, no capabilities,
an unprivileged user, and CPU, memory, PID, output and wall-clock limits.

For Compose, pre-pull the image on the judge host, set `JUDGE_MODE=remote` and a long random
`JUDGE_WORKER_KEY` in `deploy/.env`, then run `docker compose --profile judge up --build`.
Only the internal judge worker mounts the Docker socket; no worker port is published.
The backend talks to the worker over the Compose network using the shared key.
The Docker socket grants the worker root-equivalent control of that host: run it only on a
dedicated disposable judge host, never on a machine containing sensitive data.
Docker containers are not a complete security boundary; use a hardened isolated worker or VM
for public deployment. The default is the existing placeholder. `JUDGE_MODE=docker` also
supports a local backend process with a pre-provisioned Docker daemon. The real
judge supports Python only and requires test cases on each task.

Run the real-container checks with `JUDGE_INTEGRATION=1 JUDGE_MODE=docker pytest tests/test_docker_judge.py`.

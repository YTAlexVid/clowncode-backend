# Python judge

The Docker judge executes configured stdin/stdout test cases in one ephemeral container per test.
The image `python:3.12-alpine` must be pulled beforehand; set `JUDGE_IMAGE` to use a different
pre-provisioned image. Containers have no network, a read-only filesystem, no capabilities,
an unprivileged user, and CPU, memory, PID, output and wall-clock limits.

The backend process needs a Docker CLI and access to a Docker daemon. The standard Compose
backend image does not provide that access: provision a dedicated judge host/daemon before
enabling it in deployment. Do not expose a privileged host Docker socket to an untrusted client.
Docker containers are not a complete security boundary; use a hardened isolated worker or VM
for public deployment. The default is the existing placeholder. Set `JUDGE_MODE=docker` on
a dedicated judge host after provisioning Docker and the image. The real
judge supports Python only and requires test cases on each task.

Run the real-container checks with `JUDGE_INTEGRATION=1 JUDGE_MODE=docker pytest tests/test_docker_judge.py`.

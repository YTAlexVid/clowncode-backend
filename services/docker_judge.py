"""Run Python submissions in short-lived, resource-limited Docker containers.

The Docker daemon must be separately provisioned and the image pre-pulled.
Docker's isolation is a defense in depth measure, not a VM security boundary.
"""
import os
import subprocess
import tempfile
import time
import uuid

from services.judge import IJudge, JudgeResult, TestCaseResult

IMAGE = os.getenv('JUDGE_IMAGE', 'python:3.12-alpine')
TIMEOUT_SECONDS = 3
MAX_OUTPUT = 64 * 1024


class DockerJudge(IJudge):
    def evaluate(self, task, language, code):
        if language != 'python':
            raise ValueError('Only Python is supported by the judge')
        cases = getattr(task, 'test_cases', None) or []
        if not cases:
            raise ValueError('No test cases configured for this task')
        if len(code.encode()) > 65536:
            raise ValueError('Solution is too large')
        results = []
        verdict = 'accepted'
        started = time.monotonic()
        for index, case in enumerate(cases):
            if len(case['input'].encode()) > 4096:
                raise ValueError('Test input is too large')
            name = 'clowncode-judge-' + uuid.uuid4().hex
            command = ['docker', 'run', '--name', name, '--pull=never', '--network=none', '--read-only',
                       '--cap-drop=ALL', '--security-opt=no-new-privileges', '--pids-limit=32',
                       '--memory=128m', '--cpus=0.5', '--user=65534:65534', '--tmpfs=/tmp:rw,noexec,nosuid,size=8m',
                       '-i', IMAGE, 'python', '-I', '-c', code]
            try:
                with tempfile.TemporaryFile() as output:
                    process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT)
                    process.stdin.write(case['input'].encode())
                    process.stdin.close()
                    deadline = time.monotonic() + TIMEOUT_SECONDS
                    while process.poll() is None and time.monotonic() < deadline and os.fstat(output.fileno()).st_size <= MAX_OUTPUT:
                        time.sleep(0.02)
                    if process.poll() is None:
                        verdict = 'time_limit' if time.monotonic() >= deadline else 'runtime_error'
                        process.kill()
                    process.wait(timeout=2)
                    output.seek(0)
                    actual = output.read(MAX_OUTPUT).decode('utf-8', errors='replace').strip()
                    if process.returncode == 125:
                        raise RuntimeError('Docker judge image or daemon is unavailable')
                    if process.returncode and verdict != 'time_limit':
                        verdict = 'runtime_error'
                    expected = case['output'].strip()
                    passed = process.returncode == 0 and actual == expected
                    if not passed and verdict == 'accepted': verdict = 'wrong_answer'
                    results.append(TestCaseResult(name=f'Test case {index + 1}', passed=passed,
                                                  expected=expected, actual=actual))
            except (OSError, subprocess.SubprocessError) as exc:
                raise RuntimeError('Docker judge is unavailable') from exc
            finally:
                try:
                    subprocess.run(['docker', 'rm', '-f', name], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=5, check=False)
                except (OSError, subprocess.SubprocessError):
                    pass
            if verdict in ('runtime_error', 'time_limit'):
                break
        return JudgeResult(status=verdict, runtime_ms=int((time.monotonic() - started) * 1000), tests=results)

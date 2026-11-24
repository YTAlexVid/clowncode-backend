"""Client for a separately deployed judge worker."""
import os

import httpx

from services.judge import IJudge, JudgeResult, TestCaseResult


class RemoteJudge(IJudge):
    def evaluate(self, task, language, code):
        url = os.getenv('JUDGE_WORKER_URL', '').rstrip('/')
        key = os.getenv('JUDGE_WORKER_KEY', '')
        if not url or not key:
            raise RuntimeError('Judge worker is not configured')
        try:
            response = httpx.post(f'{url}/evaluate', headers={'X-Judge-Key': key},
                                  json={'language': language, 'code': code, 'test_cases': task.test_cases or []},
                                  timeout=360)
        except httpx.HTTPError as exc:
            raise RuntimeError('Judge worker is unavailable') from exc
        if response.status_code == 422:
            raise ValueError('Invalid submission or task test cases')
        if response.status_code != 200:
            raise RuntimeError('Judge worker is unavailable')
        try:
            body = response.json()
            return JudgeResult(status=body['status'], runtime_ms=body['runtime_ms'],
                               tests=[TestCaseResult(**item) for item in body['tests']])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError('Invalid judge worker response') from exc

from types import SimpleNamespace

from fastapi.testclient import TestClient

from judge_worker import app
from services.judge import JudgeResult, TestCaseResult
from services.remote_judge import RemoteJudge


def test_worker_rejects_wrong_key_and_runs_valid_request(monkeypatch):
    monkeypatch.setenv('JUDGE_WORKER_KEY', 'secret')
    monkeypatch.setattr('judge_worker.DockerJudge.evaluate', lambda self, task, language, code:
                        JudgeResult('accepted', 12, [TestCaseResult('case', True, '5', '5')]))
    client = TestClient(app)
    body = {'language': 'python', 'code': 'print(5)', 'test_cases': [{'input': '', 'output': '5'}]}
    assert client.post('/evaluate', json=body).status_code == 403
    response = client.post('/evaluate', json=body, headers={'X-Judge-Key': 'secret'})
    assert response.status_code == 200
    assert response.json()['tests'][0]['passed'] is True


def test_remote_judge_translates_worker_response(monkeypatch):
    monkeypatch.setenv('JUDGE_WORKER_URL', 'http://judge')
    monkeypatch.setenv('JUDGE_WORKER_KEY', 'secret')
    def post(url, headers, json, timeout):
        assert url == 'http://judge/evaluate'
        assert headers['X-Judge-Key'] == 'secret'
        return SimpleNamespace(status_code=200, json=lambda: {
            'status': 'accepted', 'runtime_ms': 12,
            'tests': [{'name': 'case', 'passed': True, 'expected': '5', 'actual': '5'}],
        })
    monkeypatch.setattr('services.remote_judge.httpx.post', post)
    result = RemoteJudge().evaluate(SimpleNamespace(test_cases=[{'input': '', 'output': '5'}]), 'python', 'print(5)')
    assert result.passed == result.total == 1

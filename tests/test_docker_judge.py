import os
from types import SimpleNamespace

import pytest

from services.docker_judge import DockerJudge


def test_rejects_unconfigured_task_and_other_languages():
    judge = DockerJudge()
    with pytest.raises(ValueError):
        judge.evaluate(SimpleNamespace(test_cases=[]), 'python', 'print(1)')
    with pytest.raises(ValueError):
        judge.evaluate(SimpleNamespace(test_cases=[{'input': '', 'output': ''}]), 'java', 'code')


@pytest.mark.skipif(os.getenv('JUDGE_INTEGRATION') != '1', reason='requires Docker and pre-pulled judge image')
def test_docker_judge_isolated_execution():
    judge = DockerJudge()
    task = SimpleNamespace(test_cases=[{'input': '2 3', 'output': '5'}])
    assert judge.evaluate(task, 'python', 'print(sum(map(int,input().split())))').status == 'accepted'
    assert judge.evaluate(task, 'python', 'print(0)').status == 'wrong_answer'
    assert judge.evaluate(task, 'python', 'raise ValueError()').status == 'runtime_error'
    assert judge.evaluate(task, 'python', 'while True: pass').status == 'time_limit'
    network = SimpleNamespace(test_cases=[{'input': '', 'output': 'blocked'}])
    code = "import socket\ntry:\n socket.create_connection(('1.1.1.1', 53), timeout=1)\nexcept OSError:\n print('blocked')"
    assert judge.evaluate(network, 'python', code).status == 'accepted'

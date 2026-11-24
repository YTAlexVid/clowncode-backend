"""Internal-only API for the isolated Python judge."""
import hmac
import os
from dataclasses import asdict
from types import SimpleNamespace

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from services.docker_judge import DockerJudge

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class TestCase(BaseModel):
    input: str = Field(max_length=4096)
    output: str = Field(max_length=65536)


class EvaluateRequest(BaseModel):
    language: str = Field(max_length=20)
    code: str = Field(min_length=1, max_length=65536)
    test_cases: list[TestCase] = Field(min_length=1, max_length=20)


@app.post('/evaluate')
def evaluate(data: EvaluateRequest, x_judge_key: str = Header(default='')):
    key = os.getenv('JUDGE_WORKER_KEY', '')
    if not key or not hmac.compare_digest(x_judge_key, key):
        raise HTTPException(status_code=403, detail='Forbidden')
    try:
        task = SimpleNamespace(test_cases=[case.model_dump() for case in data.test_cases])
        return asdict(DockerJudge().evaluate(task, data.language, data.code))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail='Judge unavailable') from exc

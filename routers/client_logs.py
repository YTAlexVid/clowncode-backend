"""Bounded client log ingestion for diagnostics."""
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from loguru import logger
from pydantic import BaseModel, ConfigDict, Field, ValidationError

router = APIRouter(tags=["client-logs"])
MAX_BODY_BYTES = 64 * 1024


class ClientLog(BaseModel):
    model_config = ConfigDict(extra="forbid")
    level: Literal["debug", "info", "warning", "error"]
    message: str = Field(min_length=1, max_length=2000)
    page: str = Field(max_length=500)
    time: datetime


class ClientLogBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entries: list[ClientLog] = Field(min_length=1, max_length=50)


@router.post("/client-logs", status_code=202)
async def ingest_client_logs(request: Request):
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > MAX_BODY_BYTES:
            raise HTTPException(status_code=413, detail="Log batch too large")
    try:
        batch = ClientLogBatch.model_validate_json(body)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail="Invalid log batch") from exc
    for entry in batch.entries:
        # JSON encoding keeps client-controlled newlines from forging log entries.
        logger.bind(client_log=True).info(entry.model_dump_json())
    return {"accepted": len(batch.entries)}

from typing import Literal, Optional, get_args

from fastapi import APIRouter, Cookie, Request, Response
from pydantic import BaseModel

Language = Literal["en", "ru", "be"]
LANGUAGES = get_args(Language)
router = APIRouter(prefix="/preferences", tags=["preferences"])


class LanguagePreference(BaseModel):
    language: Language


@router.get("/language", response_model=LanguagePreference, summary="Прочитать язык интерфейса")
def get_language(response: Response, lang: Optional[str] = Cookie(default=None)):
    response.headers["Cache-Control"] = "no-store"
    return {"language": lang if lang in LANGUAGES else "en"}


@router.put("/language", response_model=LanguagePreference, summary="Сохранить язык интерфейса")
def save_language(data: LanguagePreference, request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(
        "lang", data.language, max_age=365 * 24 * 60 * 60,
        httponly=True, samesite="lax", secure=request.url.scheme == "https",
    )
    return data

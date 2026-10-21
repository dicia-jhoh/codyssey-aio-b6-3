"""홈 화면 — GET / (공개). 로그인 여부에 따라 보이는 버튼이 다르다(templates/home.html)."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from templating import templates

router = APIRouter(tags=["home"])


@router.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "home.html", {})

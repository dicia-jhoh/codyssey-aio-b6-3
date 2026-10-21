"""Jinja2 템플릿 설정 한 곳 — 라우터·예외 처리기가 같은 인스턴스를 쓴다."""

from fastapi.templating import Jinja2Templates

from database import BASE_DIR

templates = Jinja2Templates(directory=BASE_DIR / "templates")

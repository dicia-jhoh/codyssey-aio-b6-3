"""Jinja2 템플릿 설정 한 곳 — 모든 화면에 "지금 로그인한 사람"과 한 번짜리 안내를 넣어 준다.

context processor 는 TemplateResponse 를 만들 때마다 자동으로 불린다. 그래서 라우터가
current_user 를 일일이 넘기지 않아도 머리글이 로그인 상태에 따라 바뀐다(요구사항 3).
세션만 읽고 DB 는 보지 않는다 — 전역 예외 처리기 화면(Depends 가 안 도는 곳)에서도 쓰기 위해서다.
보호 경로에서는 require_login 이 DB 와 대조해 낡은 세션을 이미 비워 둔다.
"""

from fastapi import Request
from fastapi.templating import Jinja2Templates

from auth.session import MEMBER_ID, MEMBER_NAME, pop_flash
from database import BASE_DIR


def _session_context(request: Request) -> dict:
    if "session" not in request.scope:  # SessionMiddleware 바깥(서버 오류 화면 등)
        return {"current_user": None, "flash": None}
    session = request.session
    user = None
    if isinstance(session.get(MEMBER_ID), int):
        user = {"id": session[MEMBER_ID], "name": session.get(MEMBER_NAME, "")}
    return {"current_user": user, "flash": pop_flash(request)}


templates = Jinja2Templates(directory=BASE_DIR / "templates", context_processors=[_session_context])

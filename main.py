"""앱 시작점 — `uvicorn main:app` 이 이 파일의 app 을 띄운다.

여기서 하는 일은 조립뿐이다: 테이블·예시 데이터 → 세션 미들웨어 → 라우터 → 전역 예외 처리기.
"""

import os
from contextlib import asynccontextmanager
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

import models  # noqa: F401 — 모델 클래스를 import 해야 Base.metadata 에 테이블이 등록된다
from auth.dependencies import LoginRequired
from database import Base, SessionLocal, engine
from routers import auth, books, dashboard, home, loans, members, posts
from seed import seed_if_empty
from services.errors import AppError
from templating import templates

# 세션 쿠키 서명 열쇠. 이 값을 아는 사람은 아무 회원으로나 위장한 쿠키를 만들 수 있으므로
# 실제로 배포할 때는 반드시 환경변수 SECRET_KEY 로 긴 무작위 값을 준다.
# 기본값은 "내 컴퓨터에서 따라 해 보기"용이다(README 「세션을 고른 이유」).
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me-club-bookshelf")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 서버가 켜질 때 한 번 — 테이블이 없으면 만들고, 회원이 없으면 테스트 계정·예시 책을 넣는다.
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(title="동아리 책장", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="club_session",
    max_age=60 * 60 * 8,  # 8시간 뒤 다시 로그인
    same_site="lax",  # 다른 사이트에서 보낸 POST 에는 쿠키가 안 실린다(CSRF 1차 방어)
    https_only=False,  # 로컬 http 실습용. HTTPS 로 배포하면 True
)
for module in (home, auth, dashboard, books, loans, members, posts):
    app.include_router(module.router)


# --- 전역 예외 처리(보너스 1) ---------------------------------------------
def _error_page(request: Request, status_code: int, title: str, message: str):
    return templates.TemplateResponse(
        request, "error.html", {"title": title, "message": message, "status_code": status_code},
        status_code=status_code,
    )


@app.exception_handler(LoginRequired)
async def login_required(request: Request, exc: LoginRequired):
    # 비로그인으로 보호 경로에 오면 로그인 화면으로. 다 끝나면 원래 가려던 곳으로 돌려보낸다.
    url = "/login" + (f"?next={quote(exc.next_path, safe='/')}" if exc.next_path else "")
    return RedirectResponse(url, status_code=303)


@app.exception_handler(AppError)
async def app_error(request: Request, exc: AppError):
    # 없는 데이터(404) · 남의 것(403) · 상태 규칙 위반(409)을 같은 모양의 화면으로.
    return _error_page(request, exc.status_code, exc.title, exc.message)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return _error_page(request, 404, "해당 데이터를 찾을 수 없습니다",
                           "요청한 페이지를 찾을 수 없습니다.")
    return await http_exception_handler(request, exc)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000)

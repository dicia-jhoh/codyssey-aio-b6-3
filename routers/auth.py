"""로그인·회원가입·로그아웃 — 공개 경로. 실제 확인은 AuthService, 세션 기록은 auth.session."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse

from auth import session
from auth.session import safe_next, session_member_id
from routers import see_other
from seed import DEMO_ACCOUNTS
from services.auth_service import AuthService, get_auth_service
from services.errors import FormError
from templating import templates

router = APIRouter(tags=["auth"])

Service = Annotated[AuthService, Depends(get_auth_service)]
Text = Annotated[str, Form()]
LOGIN_FAILED = "아이디 또는 비밀번호가 올바르지 않습니다."


def _login_page(request: Request, *, next_path: str, username: str = "", error: str = "",
                status_code: int = 200):
    return templates.TemplateResponse(
        request, "auth/login.html",
        {"next": next_path, "username": username, "error": error,
         "demo_accounts": [(u, p) for u, _, p in DEMO_ACCOUNTS]},
        status_code=status_code,
    )


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request, next: str = ""):
    if session_member_id(request) is not None:
        return see_other(safe_next(next))  # 이미 로그인했으면 폼 대신 바로 들여보낸다
    return _login_page(request, next_path=safe_next(next))


@router.post("/login")
def login(request: Request, service: Service, username: Text = "", password: Text = "",
          next: Text = ""):
    member = service.authenticate(username, password)
    if member is None:
        # 실패: 리다이렉트하지 않고 폼을 다시 그린다(아이디는 남기고 비밀번호는 비운다).
        return _login_page(request, next_path=safe_next(next), username=username,
                           error=LOGIN_FAILED, status_code=401)
    session.login(request, member)
    session.flash(request, f"로그인했습니다. {member.name}님 환영합니다!")
    return see_other(safe_next(next))


@router.get("/signup", response_class=HTMLResponse)
def signup_form(request: Request):
    return templates.TemplateResponse(request, "auth/signup.html", {"values": {}, "errors": {}})


@router.post("/signup")
def signup(request: Request, service: Service, username: Text = "", name: Text = "",
           password: Text = "", password_confirm: Text = ""):
    try:
        member = service.signup(username, name, password, password_confirm)
    except FormError as exc:
        return templates.TemplateResponse(
            request, "auth/signup.html", {"values": exc.values, "errors": exc.errors},
            status_code=422,
        )
    session.login(request, member)  # 가입하면 바로 로그인된 상태로 시작한다
    session.flash(request, f"가입을 환영합니다, {member.name}님!")
    return see_other("/app")


@router.post("/logout")
def logout(request: Request):
    # 로그아웃도 상태를 바꾸므로 POST 폼 버튼으로만 받는다(링크 미리보기가 로그아웃시키지 않게).
    session.logout(request)
    session.flash(request, "로그아웃했습니다.")
    return see_other("/")

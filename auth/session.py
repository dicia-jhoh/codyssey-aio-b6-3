"""로그인 세션 — Starlette SessionMiddleware 가 주는 request.session(서명된 쿠키)을 다룬다.

쿠키에는 회원 번호와 화면에 보일 이름만 넣는다. 쿠키 내용은 서명(위조 방지)은 되지만
암호화는 아니라서 누구나 base64 로 풀어 볼 수 있다 — 그래서 비밀번호 같은 건 절대 넣지 않는다.
"""

from fastapi import Request

from schemas.member import MemberOut

MEMBER_ID = "member_id"
MEMBER_NAME = "member_name"
FLASH = "flash"


def login(request: Request, member: MemberOut) -> None:
    # 로그인 직전에 세션을 비운다 — 로그인 전에 심어 둔 세션을 그대로 이어 쓰는
    # "세션 고정" 공격을 막고, 다른 사람의 흔적(flash 등)도 남기지 않는다.
    request.session.clear()
    request.session[MEMBER_ID] = member.id
    request.session[MEMBER_NAME] = member.name


def logout(request: Request) -> None:
    request.session.clear()


def session_member_id(request: Request) -> int | None:
    value = request.session.get(MEMBER_ID)
    return value if isinstance(value, int) else None


def flash(request: Request, message: str) -> None:
    """리다이렉트 다음 화면에 한 번만 보여 줄 안내(PRG 와 짝)."""
    request.session[FLASH] = message


def pop_flash(request: Request) -> str | None:
    return request.session.pop(FLASH, None)


def safe_next(target: str | None, default: str = "/app") -> str:
    """로그인 뒤 돌아갈 주소 — 우리 사이트 안의 경로만 허용한다(열린 리다이렉트 방지).

    `//evil.com`·`/\\evil.com` 은 브라우저가 다른 사이트로 해석하므로 막는다.
    """
    if not target or not target.startswith("/") or target.startswith(("//", "/\\")):
        return default
    return target

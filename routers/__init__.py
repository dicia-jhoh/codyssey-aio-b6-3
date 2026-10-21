"""라우터 — 요청을 받아 서비스를 부르고, 화면(TemplateResponse)이나 리다이렉트를 돌려준다.

공개: home(/) · auth(/login · /signup · /logout)
보호: dashboard · books · loans · members · posts — 전부 /app 아래, 라우터 단위로 require_login
"""

from fastapi.responses import RedirectResponse


def see_other(url: str) -> RedirectResponse:
    """POST 다음에는 항상 303 See Other — 브라우저가 다음 요청을 GET 으로 바꿔 보낸다(PRG)."""
    return RedirectResponse(url, status_code=303)

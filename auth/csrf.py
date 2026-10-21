"""다른 사이트에서 보낸 POST 막기 — Origin(없으면 Referer) 머리글이 우리 주소와 같은지 본다.

SameSite=Lax 쿠키는 "다른 사이트의 POST 에 쿠키를 싣지 않는" 것까지만 막는다. 공격자가
자기 아이디로 로그인 폼을 몰래 제출시키면(로그인 CSRF) 응답 쿠키는 그대로 저장돼 피해자가
공격자 계정에 로그인된 채로 쓰게 된다. 브라우저는 폼 POST 에 Origin 을 붙여 보내므로
그 값이 우리 출처(스킴·호스트·포트)와 다르면 거절한다. 머리글이 아예 없는 요청(curl·테스트)은 브라우저가
아니라 다른 사이트가 시킬 수 없으므로 통과시킨다.
"""

from urllib.parse import urlsplit

from fastapi import Request

from services.errors import ForbiddenError

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def same_origin_only(request: Request) -> None:
    if request.method not in UNSAFE_METHODS:
        return
    source = request.headers.get("origin") or request.headers.get("referer")
    if source is None:
        return
    # 출처 = 스킴 + 호스트 + 포트. http 와 https 는 다른 출처다 — 같은 호스트의 http 페이지가
    # https 앱에 폼을 보내는 것도 막는다. "null" 출처도 여기서 걸린다.
    # (TLS 를 앞단 프록시가 풀어 주는 배포라면 uvicorn --proxy-headers 로 원래 스킴을 받아야 한다.)
    parts = urlsplit(source)
    if (parts.scheme, parts.netloc) != (request.url.scheme, request.headers.get("host")):
        raise ForbiddenError("다른 사이트에서 보낸 요청은 받지 않습니다.")

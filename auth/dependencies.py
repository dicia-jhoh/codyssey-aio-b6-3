"""보호 경로 가드 — FastAPI Depends 로 "로그인했나"를 확인한다.

    router = APIRouter(prefix="/app/books", dependencies=[Depends(require_login)])

이렇게 라우터에 걸면 그 아래 모든 경로가 로그인 필수가 된다. 핸들러가 현재 회원이
필요하면 `member: CurrentMember` 인자로 받는다 — FastAPI 가 같은 요청 안에서는
require_login 결과를 재사용하므로 DB 조회는 한 번뿐이다.
"""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from auth.session import logout, session_member_id
from database import get_db
from repositories.member_repository import MemberRepository
from schemas.member import MemberOut


class LoginRequired(Exception):
    """비로그인 상태로 보호 경로에 왔다 — main.py 처리기가 /login?next=… 로 보낸다."""

    def __init__(self, next_path: str | None) -> None:
        super().__init__(next_path or "")
        self.next_path = next_path


def require_login(request: Request, db: Session = Depends(get_db)) -> MemberOut:
    member_id = session_member_id(request)
    member = MemberRepository(db).get(member_id) if member_id is not None else None
    if member is None:
        # 쿠키는 있는데 회원이 DB 에 없으면(DB 를 지웠다 등) 낡은 세션이니 비운다.
        logout(request)
        # 로그인 뒤 돌아갈 곳은 GET 화면만 — POST 주소(/borrow 등)로 GET 하면 405 가 난다.
        next_path = None
        if request.method == "GET":
            next_path = request.url.path + (f"?{request.url.query}" if request.url.query else "")
        raise LoginRequired(next_path)
    return MemberOut.model_validate(member)


CurrentMember = Annotated[MemberOut, Depends(require_login)]

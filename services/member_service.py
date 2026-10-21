"""회원 서비스 — 회원 상세(관계로 딸린 대여 기록·게시글 함께)."""

from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from repositories.member_repository import MemberRepository
from schemas.loan import LoanOut
from schemas.member import MemberDetail, MemberOut
from schemas.post import PostOut
from services.errors import NotFoundError


class MemberService:
    def __init__(self, members: MemberRepository) -> None:
        self.members = members

    def get_detail(self, member_id: int) -> MemberDetail:
        member = self.members.get_detail(member_id)
        if member is None:
            raise NotFoundError(f"{member_id}번 회원을 찾을 수 없습니다.")
        # member.loans · member.posts — relationship 이 SQL 을 대신 써서 DB 에서 읽어 온다.
        return MemberDetail(
            member=MemberOut.model_validate(member),
            loans=[LoanOut.of(x) for x in member.loans],
            posts=[PostOut.of(p) for p in member.posts],
        )


def get_member_service(db: Session = Depends(get_db)) -> MemberService:
    return MemberService(MemberRepository(db))

"""회원 저장소."""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from models.loan import Loan
from models.member import Member


class UsernameTakenError(Exception):
    """username 유일 제약에 걸렸다 — 거의 동시에 같은 아이디로 두 번 가입한 경우."""


class MemberRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, member_id: int) -> Member | None:
        return self.db.get(Member, member_id)

    def get_detail(self, member_id: int) -> Member | None:
        """회원 상세용 — 대여 기록(+책)·게시글을 미리 한꺼번에 읽어 줄마다 쿼리가 늘지 않게."""
        stmt = (
            select(Member)
            .where(Member.id == member_id)
            .options(selectinload(Member.loans).selectinload(Loan.book),
                     selectinload(Member.posts))
        )
        return self.db.scalar(stmt)

    def get_by_username(self, username: str) -> Member | None:
        return self.db.scalar(select(Member).where(Member.username == username))

    def count(self) -> int:
        return self.db.scalar(select(func.count()).select_from(Member)) or 0

    def add(self, username: str, name: str, password_hash: str) -> Member:
        member = Member(username=username, name=name, password_hash=password_hash)
        self.db.add(member)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise UsernameTakenError(username) from exc
        self.db.refresh(member)
        return member

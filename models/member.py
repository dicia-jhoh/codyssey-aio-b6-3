"""회원 — 로그인하는 사람. 대여 기록(Loan)과 게시글(Post)의 부모."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.loan import Loan
    from models.post import Post

USERNAME_MAX = 20
NAME_MAX = 20


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(USERNAME_MAX), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(NAME_MAX))
    # 비밀번호 원문은 어디에도 저장하지 않는다 — bcrypt 해시만(auth/security.py).
    password_hash: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # [삭제 정책: 회원 → 대여 기록 = 막는다(RESTRICT)]
    # 대여 기록은 "누가 어떤 책을 아직 갖고 있나"를 알려 주는 장부다. 회원을 지웠다고 장부가
    # 같이 사라지면 빌려 간 책을 찾을 길이 없다. 그래서 cascade 삭제를 걸지 않고, DB 외래키도
    # ondelete="RESTRICT"(models/loan.py)로 둔다. passive_deletes="all" 은 ORM 이 자식의
    # member_id 를 몰래 NULL 로 바꾸지 말고 DB 의 RESTRICT 판단에 맡기라는 뜻이다.
    # → 대여 기록이 있는 회원은 지울 수 없다(tests/test_models.py 가 확인).
    loans: Mapped[list["Loan"]] = relationship(
        back_populates="member", passive_deletes="all", order_by="Loan.borrowed_at.desc()"
    )

    # [삭제 정책: 회원 → 게시글 = 함께 지운다(all, delete-orphan)]
    # 게시글은 그 회원이 쓴 개인 기록이라 회원이 탈퇴하면 남길 이유가 없다(작성자 없는 글이
    # 남으면 "누가 썼나"를 보여 줄 수 없다). 글만 따로 떼어 내도(orphan) 지워진다.
    posts: Mapped[list["Post"]] = relationship(
        back_populates="author", cascade="all, delete-orphan", order_by="Post.id.desc()"
    )

    def __repr__(self) -> str:
        return f"Member(id={self.id!r}, username={self.username!r})"

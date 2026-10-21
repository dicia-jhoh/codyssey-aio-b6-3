"""대여 기록 — "누가(Member) 어떤 책(Book)을 언제 빌리고 돌려줬나" 한 줄.

회원과 책은 서로 여러 개라 N:M 이지만, 과제 제약(N:M 금지)에 따라 이 중간 모델로 풀었다.
그래서 관계는 Member 1:N Loan, Book 1:N Loan 두 개다. 중간 모델이라 "상태"를 담을 수 있다.

상태 변화(핵심 비즈니스 기능): BORROWED(대여중) ──반납──▶ RETURNED(반납완료)
"""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.book import Book
    from models.member import Member


class LoanStatus(str, Enum):  # StrEnum 은 3.11+ 라 3.10 호환으로 str 을 섞는다
    BORROWED = "BORROWED"
    RETURNED = "RETURNED"

    @property
    def label(self) -> str:
        return {"BORROWED": "대여중", "RETURNED": "반납완료"}[self.value]


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        # 한 책은 동시에 한 사람만 빌릴 수 있다 — "대여중" 줄은 책마다 최대 1개.
        # 서비스가 먼저 확인하지만, 두 요청이 동시에 와서 둘 다 확인을 통과해도 DB 가 막는다.
        Index(
            "uq_loans_one_active_per_book",
            "book_id",
            unique=True,
            sqlite_where=text("status = 'BORROWED'"),
            postgresql_where=text("status = 'BORROWED'"),  # 다른 DB 에서도 "대여중만" 조건 유지
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # 회원이 지워져도 장부는 남아야 한다 → RESTRICT (models/member.py 주석)
    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id", ondelete="RESTRICT"), index=True
    )
    # 책이 지워지면 그 책의 기록도 지운다 → CASCADE (models/book.py 주석)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(10), default=LoanStatus.BORROWED)
    borrowed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    due_at: Mapped[datetime] = mapped_column(DateTime)
    returned_at: Mapped[datetime | None] = mapped_column(DateTime, default=None)

    member: Mapped["Member"] = relationship(back_populates="loans")
    book: Mapped["Book"] = relationship(back_populates="loans")

    def __repr__(self) -> str:
        return f"Loan(id={self.id!r}, book_id={self.book_id!r}, status={self.status!r})"

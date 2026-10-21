"""도서 — 동아리 책장에 꽂힌 책 한 권. 대여 기록(Loan)의 부모."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.loan import Loan

TITLE_MAX = 100
AUTHOR_MAX = 50


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(TITLE_MAX))
    author: Mapped[str] = mapped_column(String(AUTHOR_MAX))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # [삭제 정책: 책 → 대여 기록 = 함께 지운다(all, delete-orphan)]
    # 책장에서 뺀(폐기한) 책의 대여 기록은 더 이상 찾을 책이 없으니 남겨 둘 이유가 없다.
    # 단, 지금 누가 빌려 간 책(대여중)을 지우면 "그 책을 돌려받아야 한다"는 사실까지 사라지므로
    # 그 경우는 막는다 — 반납된 책만 지울 수 있다. 실제 삭제는 "대여중 아님"을 조건으로 건 SQL
    # 한 문장(BookRepository.delete_if_not_on_loan)이라, 그 기록은 DB 외래키 CASCADE 가 지운다.
    loans: Mapped[list["Loan"]] = relationship(
        back_populates="book", cascade="all, delete-orphan", order_by="Loan.borrowed_at.desc()"
    )

    def __repr__(self) -> str:
        return f"Book(id={self.id!r}, title={self.title!r})"

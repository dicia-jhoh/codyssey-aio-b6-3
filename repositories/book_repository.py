"""도서 저장소 — 검색·상태 필터는 SQL 조건을 그때그때 붙이는 동적 쿼리로 만든다."""

# 클래스 안에 list() 메서드가 있어 3.13 이하에서는 list[int] 주석이 그 메서드를 가리킨다 — 주석을 문자열로 미뤄 피한다
from __future__ import annotations

from sqlalchemy import delete, exists, or_, select
from sqlalchemy.orm import Session, selectinload

from models.book import Book
from models.loan import Loan, LoanStatus


def _active_exists():
    """책마다 "지금 대여중인 기록이 있나" — 바깥 쿼리의 Book 과 이어지는(상관) 하위 쿼리."""
    return exists().where(Loan.book_id == Book.id, Loan.status == LoanStatus.BORROWED)


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, keyword: str | None = None, status: str | None = None) -> list[Book]:
        stmt = select(Book).order_by(Book.id)
        if keyword:
            stmt = stmt.where(
                or_(Book.title.contains(keyword, autoescape=True),
                    Book.author.contains(keyword, autoescape=True))
            )
        if status == "available":
            stmt = stmt.where(~_active_exists())
        elif status == "borrowed":
            stmt = stmt.where(_active_exists())
        return list(self.db.scalars(stmt))

    def active_loans_for(self, book_ids: list[int]) -> dict[int, Loan]:
        """목록 화면용 — 지난 대여 이력은 빼고 "지금 대여중" 줄만(+빌린 회원) 한 번에 읽는다."""
        if not book_ids:
            return {}
        stmt = (
            select(Loan)
            .options(selectinload(Loan.member))
            .where(Loan.book_id.in_(book_ids), Loan.status == LoanStatus.BORROWED)
        )
        return {loan.book_id: loan for loan in self.db.scalars(stmt)}

    def get(self, book_id: int) -> Book | None:
        return self.db.get(Book, book_id)

    def get_detail(self, book_id: int) -> Book | None:
        """상세 화면용 — 대여 이력과 각 줄의 회원까지 미리 읽어 줄마다 쿼리가 늘지 않게."""
        stmt = (
            select(Book)
            .where(Book.id == book_id)
            .options(selectinload(Book.loans).selectinload(Loan.member))
        )
        return self.db.scalar(stmt)

    def add(self, title: str, author: str) -> Book:
        book = Book(title=title, author=author)
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        return book

    def delete_if_not_on_loan(self, book_id: int) -> bool:
        """대여중이 아닐 때만 지운다 — "확인"과 "삭제"를 SQL 한 문장으로 묶었다.

        따로 하면 확인한 직후 누가 빌려도 지워지고, 그 대여 기록까지 CASCADE 로 사라진다.
        한 문장이면 DB 가 그 사이에 끼어들 틈을 주지 않는다. 대여 기록 삭제는 외래키
        ondelete="CASCADE"(models/loan.py)가 한다. 지웠으면 True, 못 지웠으면 False —
        못 지운 까닭(대여중 / 그사이 누가 먼저 지움)은 부르는 쪽이 get() 으로 다시 가른다.
        """
        stmt = delete(Book).where(Book.id == book_id, ~_active_exists())
        deleted = self.db.execute(stmt).rowcount
        self.db.commit()
        return deleted == 1

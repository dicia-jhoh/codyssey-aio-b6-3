"""도서 저장소 — 검색·상태 필터는 SQL 조건을 그때그때 붙이는 동적 쿼리로 만든다."""

from sqlalchemy import exists, or_, select
from sqlalchemy.orm import Session, selectinload

from models.book import Book
from models.loan import Loan, LoanStatus

# 책마다 "지금 대여중인 기록이 있나" — 상태 필터에 쓴다.
_ACTIVE = exists().where(Loan.book_id == Book.id, Loan.status == LoanStatus.BORROWED)


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, keyword: str | None = None, status: str | None = None) -> list[Book]:
        stmt = (
            select(Book)
            .options(selectinload(Book.loans).selectinload(Loan.member))  # N+1 방지
            .order_by(Book.id)
        )
        if keyword:
            stmt = stmt.where(
                or_(Book.title.contains(keyword, autoescape=True),
                    Book.author.contains(keyword, autoescape=True))
            )
        if status == "available":
            stmt = stmt.where(~_ACTIVE)
        elif status == "borrowed":
            stmt = stmt.where(_ACTIVE)
        return list(self.db.scalars(stmt))

    def get(self, book_id: int) -> Book | None:
        return self.db.get(Book, book_id)

    def add(self, title: str, author: str) -> Book:
        book = Book(title=title, author=author)
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        return book

    def delete(self, book: Book) -> None:
        self.db.delete(book)  # 대여 기록은 cascade 로 같이 지워진다(models/book.py)
        self.db.commit()

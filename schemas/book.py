"""도서 입력(BookIn)·출력(BookOut, BookDetail)."""

from pydantic import BaseModel, field_validator

from models.book import AUTHOR_MAX, TITLE_MAX, Book
from models.loan import Loan, LoanStatus
from schemas.common import clean
from schemas.loan import LoanOut


class BookIn(BaseModel):
    title: str
    author: str

    @field_validator("title")
    @classmethod
    def _title(cls, v: str) -> str:
        return clean(v, required_msg="책 제목을 입력하세요.", max_len=TITLE_MAX,
                     too_long_msg=f"책 제목은 {TITLE_MAX}자 이하로 입력하세요.")

    @field_validator("author")
    @classmethod
    def _author(cls, v: str) -> str:
        return clean(v, required_msg="저자를 입력하세요.", max_len=AUTHOR_MAX,
                     too_long_msg=f"저자는 {AUTHOR_MAX}자 이하로 입력하세요.")


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    active_loan: LoanOut | None  # 지금 대여중이면 그 기록, 아니면 None

    @property
    def available(self) -> bool:
        return self.active_loan is None

    @classmethod
    def of(cls, book: Book, active: Loan | None) -> "BookOut":
        """active = 지금 대여중인 기록(없으면 None). 목록은 따로 모아 읽고, 상세는 이력에서 고른다."""
        return cls(id=book.id, title=book.title, author=book.author,
                   active_loan=LoanOut.of(active) if active else None)


class BookDetail(BaseModel):
    """도서 상세 — 책 + 관계(1:N)로 딸린 대여 이력 전체."""

    book: BookOut
    history: list[LoanOut]

    @classmethod
    def of(cls, book: Book) -> "BookDetail":
        active = next((x for x in book.loans if x.status == LoanStatus.BORROWED), None)
        return cls(book=BookOut.of(book, active), history=[LoanOut.of(x) for x in book.loans])

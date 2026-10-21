"""도서 서비스 — 목록(검색·상태 필터)·상세(대여 이력)·등록·삭제."""

from fastapi import Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session

from database import get_db
from repositories.book_repository import BookRepository
from schemas.book import BookDetail, BookIn, BookOut
from schemas.common import error_messages
from services.errors import BusinessRuleError, FormError, NotFoundError

STATUS_FILTERS = {"available": "대여 가능", "borrowed": "대여중"}


class BookService:
    def __init__(self, books: BookRepository) -> None:
        self.books = books

    def list_books(self, keyword: str = "", status: str = "") -> list[BookOut]:
        keyword = keyword.strip() or None
        status = status if status in STATUS_FILTERS else None  # 모르는 값은 "전체"
        books = self.books.list(keyword, status)
        active = self.books.active_loans_for([b.id for b in books])
        return [BookOut.of(b, active.get(b.id)) for b in books]

    def get_detail(self, book_id: int) -> BookDetail:
        book = self.books.get_detail(book_id)
        if book is None:
            raise NotFoundError(f"{book_id}번 책을 찾을 수 없습니다.")
        return BookDetail.of(book)

    def create_book(self, title: str, author: str) -> BookOut:
        try:
            data = BookIn(title=title, author=author)
        except ValidationError as exc:
            raise FormError(error_messages(exc), {"title": title, "author": author}) from exc
        return BookOut.of(self.books.add(data.title, data.author), None)

    def delete_book(self, book_id: int) -> str:
        book = self.books.get(book_id)
        if book is None:
            raise NotFoundError(f"{book_id}번 책을 찾을 수 없습니다.")
        title = book.title
        # 삭제 정책(models/book.py): 반납된 기록은 같이 지우지만, 지금 누가 갖고 있는 책은
        # 지우면 돌려받을 근거가 사라지므로 막는다. 확인과 삭제는 저장소가 한 문장으로 한다.
        if not self.books.delete_if_not_on_loan(book_id):
            if self.books.get(book_id) is None:  # 확인 직후 다른 요청이 먼저 지웠다
                raise NotFoundError(f"{book_id}번 책을 찾을 수 없습니다.")
            raise BusinessRuleError(
                f"「{title}」은(는) 대여중이라 삭제할 수 없습니다. 반납된 뒤에 삭제하세요."
            )
        return title


def get_book_service(db: Session = Depends(get_db)) -> BookService:
    return BookService(BookRepository(db))

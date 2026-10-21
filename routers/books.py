"""도서 — /app/books (보호). 목록·검색·필터 / 상세(대여 이력) / 등록 / 대여 / 삭제."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse

from auth.dependencies import CurrentMember, require_login
from auth.session import flash
from routers import see_other
from services.book_service import STATUS_FILTERS, BookService, get_book_service
from services.errors import FormError
from services.loan_service import LoanService, get_loan_service
from templating import templates

router = APIRouter(prefix="/app/books", tags=["books"], dependencies=[Depends(require_login)])

Books = Annotated[BookService, Depends(get_book_service)]
Loans = Annotated[LoanService, Depends(get_loan_service)]
Text = Annotated[str, Form()]


@router.get("", response_class=HTMLResponse)
def list_books(request: Request, books: Books, member: CurrentMember, q: str = "",
               status: str = ""):
    return templates.TemplateResponse(
        request, "books/list.html",
        {"books": books.list_books(q, status), "q": q.strip(),
         "status": status if status in STATUS_FILTERS else "", "filters": STATUS_FILTERS,
         "member": member},
    )


@router.get("/new", response_class=HTMLResponse)
def new_book_form(request: Request):
    return templates.TemplateResponse(request, "books/form.html", {"values": {}, "errors": {}})


@router.post("")
def create_book(request: Request, books: Books, title: Text = "", author: Text = ""):
    try:
        book = books.create_book(title, author)
    except FormError as exc:
        return templates.TemplateResponse(
            request, "books/form.html", {"values": exc.values, "errors": exc.errors},
            status_code=422,
        )
    flash(request, f"「{book.title}」을(를) 책장에 꽂았습니다.")
    return see_other(f"/app/books/{book.id}")


@router.get("/{book_id:int}", response_class=HTMLResponse)
def book_detail(request: Request, book_id: int, books: Books, member: CurrentMember):
    return templates.TemplateResponse(
        request, "books/detail.html", {"detail": books.get_detail(book_id), "member": member}
    )


@router.post("/{book_id:int}/borrow")
def borrow_book(request: Request, book_id: int, loans: Loans, member: CurrentMember):
    loan = loans.borrow(member.id, book_id)  # 규칙 위반은 서비스가 던지고 전역 처리기가 보여 준다
    flash(request, f"「{loan.book_title}」을(를) 빌렸습니다. "
                   f"반납 기한은 {loan.due_at:%Y-%m-%d} 입니다.")
    return see_other(f"/app/books/{book_id}")


@router.post("/{book_id:int}/delete")
def delete_book(request: Request, book_id: int, books: Books):
    title = books.delete_book(book_id)
    flash(request, f"「{title}」을(를) 책장에서 뺐습니다.")
    return see_other("/app/books")

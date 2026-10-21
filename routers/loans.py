"""대여 기록 — /app/loans (보호). 반납 = 상태 변경 BORROWED → RETURNED."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from auth.dependencies import CurrentMember, require_login
from auth.session import flash
from routers import see_other
from services.loan_service import LoanService, get_loan_service

router = APIRouter(prefix="/app/loans", tags=["loans"], dependencies=[Depends(require_login)])


@router.post("/{loan_id:int}/return")
def return_loan(request: Request, loan_id: int, member: CurrentMember,
                loans: Annotated[LoanService, Depends(get_loan_service)]):
    loan = loans.return_loan(member.id, loan_id)
    flash(request, f"「{loan.book_title}」을(를) 반납했습니다. 상태: 대여중 → {loan.status_label}")
    # 결과 확인: 책 상세의 대여 이력에서 방금 바뀐 상태(반납완료·반납일시)가 보인다
    return see_other(f"/app/books/{loan.book_id}")

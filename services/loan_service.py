"""대여 서비스 — 이 앱의 핵심 비즈니스 기능(상태 변경)이 모두 여기 있다.

    대여 가능 ──borrow()──▶ BORROWED(대여중) ──return_loan()──▶ RETURNED(반납완료)

규칙(라우터·템플릿이 아니라 여기서만 판단한다):
1. 대여중인 책은 또 빌릴 수 없다.
2. 한 사람이 동시에 빌릴 수 있는 책은 MAX_ACTIVE 권까지.
3. 반납은 빌린 본인만, 대여중일 때만 할 수 있다.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from database import get_db
from models.loan import LoanStatus
from repositories.book_repository import BookRepository
from repositories.loan_repository import ActiveLoanExistsError, LoanLimitError, LoanRepository
from schemas.loan import LoanOut
from services.errors import BusinessRuleError, ForbiddenError, NotFoundError

MAX_ACTIVE = 3


class LoanService:
    def __init__(self, loans: LoanRepository, books: BookRepository) -> None:
        self.loans = loans
        self.books = books

    def borrow(self, member_id: int, book_id: int) -> LoanOut:
        book = self.books.get(book_id)
        if book is None:
            raise NotFoundError(f"{book_id}번 책을 찾을 수 없습니다.")
        if self.loans.active_for_book(book_id) is not None:
            raise BusinessRuleError(f"「{book.title}」은(는) 이미 대여중입니다.")
        limit_msg = f"한 사람이 동시에 빌릴 수 있는 책은 {MAX_ACTIVE}권까지입니다. 먼저 반납하세요."
        if self.loans.active_count_for_member(member_id) >= MAX_ACTIVE:
            raise BusinessRuleError(limit_msg)
        try:
            loan = self.loans.add(member_id, book_id, max_active=MAX_ACTIVE)
        except ActiveLoanExistsError as exc:
            # 위 확인과 저장 사이에 다른 사람이 먼저 빌렸다 — DB 유일 인덱스가 막아 준 경우
            raise BusinessRuleError(f"「{book.title}」은(는) 방금 다른 회원이 빌렸습니다.") from exc
        except LoanLimitError as exc:
            # 같은 회원이 거의 동시에 여러 권을 빌렸다 — 저장소가 넣은 뒤 다시 세어 되돌린 경우
            raise BusinessRuleError(limit_msg) from exc
        return LoanOut.of(loan)

    def return_loan(self, member_id: int, loan_id: int) -> LoanOut:
        loan = self.loans.get(loan_id)
        if loan is None:
            raise NotFoundError(f"{loan_id}번 대여 기록을 찾을 수 없습니다.")
        if loan.member_id != member_id:
            raise ForbiddenError("빌린 본인만 반납할 수 있습니다.")
        if loan.status != LoanStatus.BORROWED:
            raise BusinessRuleError(f"「{loan.book.title}」은(는) 이미 반납했습니다.")
        return LoanOut.of(self.loans.mark_returned(loan))

    def my_active_loans(self, member_id: int) -> list[LoanOut]:
        return [LoanOut.of(x) for x in self.loans.active_for_member(member_id)]


def get_loan_service(db: Session = Depends(get_db)) -> LoanService:
    return LoanService(LoanRepository(db), BookRepository(db))

"""대여 기록 출력(LoanOut) — 관계로 책 제목·회원 이름을 같이 담는다."""

from datetime import datetime

from pydantic import BaseModel

from models.loan import Loan, LoanStatus


class LoanOut(BaseModel):
    id: int
    book_id: int
    book_title: str
    member_id: int
    member_name: str
    status: LoanStatus
    borrowed_at: datetime
    due_at: datetime
    returned_at: datetime | None

    @property
    def status_label(self) -> str:
        return self.status.label

    @property
    def is_active(self) -> bool:
        return self.status == LoanStatus.BORROWED

    @property
    def is_overdue(self) -> bool:
        return self.is_active and datetime.now() > self.due_at

    @classmethod
    def of(cls, loan: Loan) -> "LoanOut":
        return cls(id=loan.id, book_id=loan.book_id, book_title=loan.book.title,
                   member_id=loan.member_id, member_name=loan.member.name,
                   status=LoanStatus(loan.status), borrowed_at=loan.borrowed_at,
                   due_at=loan.due_at, returned_at=loan.returned_at)

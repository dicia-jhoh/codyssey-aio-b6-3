"""대여 기록 저장소."""

from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.loan import Loan, LoanStatus

LOAN_DAYS = 14
_ACTIVE_INDEX = "uq_loans_one_active_per_book"


class ActiveLoanExistsError(Exception):
    """DB 의 '책마다 대여중 1건' 유일 인덱스에 걸렸다 — 거의 동시에 두 명이 빌린 경우."""


class LoanLimitError(Exception):
    """저장해 보니 이 회원의 대여중이 한도를 넘었다 — 거의 동시에 여러 권을 빌린 경우."""


def _is_active_index_violation(exc: IntegrityError) -> bool:
    # SQLite 는 "UNIQUE constraint failed: loans.book_id", PostgreSQL 은 인덱스 이름을 알려 준다.
    # 외래키 실패(그사이 책이 지워짐) 같은 다른 이유를 "다른 회원이 빌렸다"로 오해하지 않게 가른다.
    text = str(exc.orig)
    return _ACTIVE_INDEX in text or "UNIQUE constraint failed: loans.book_id" in text


class LoanRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, loan_id: int) -> Loan | None:
        return self.db.get(Loan, loan_id)

    def active_for_book(self, book_id: int) -> Loan | None:
        return self.db.scalar(
            select(Loan).where(Loan.book_id == book_id, Loan.status == LoanStatus.BORROWED)
        )

    def active_count_for_member(self, member_id: int) -> int:
        stmt = select(func.count()).where(
            Loan.member_id == member_id, Loan.status == LoanStatus.BORROWED
        )
        return self.db.scalar(stmt) or 0

    def active_for_member(self, member_id: int) -> list[Loan]:
        stmt = (
            select(Loan)
            .where(Loan.member_id == member_id, Loan.status == LoanStatus.BORROWED)
            .order_by(Loan.due_at)
        )
        return list(self.db.scalars(stmt))

    def add(self, member_id: int, book_id: int, max_active: int) -> Loan:
        """대여 한 줄 저장. 같은 트랜잭션 안에서 '넣은 뒤 다시 세기'로 한도를 지킨다.

        서비스가 미리 세어 보지만, 두 요청이 동시에 와서 둘 다 "아직 2권"을 보고 통과할 수
        있다. INSERT 가 쓰기 잠금을 잡은 뒤에 세면 먼저 끝난 요청의 줄까지 보이므로,
        넘쳤으면 이 요청을 되돌린다.
        """
        now = datetime.now()
        loan = Loan(member_id=member_id, book_id=book_id, status=LoanStatus.BORROWED,
                    borrowed_at=now, due_at=now + timedelta(days=LOAN_DAYS))
        self.db.add(loan)
        try:
            self.db.flush()
        except IntegrityError as exc:
            self.db.rollback()
            if _is_active_index_violation(exc):
                raise ActiveLoanExistsError(book_id) from exc
            raise
        if self.active_count_for_member(member_id) > max_active:
            self.db.rollback()
            raise LoanLimitError(member_id)
        self.db.commit()
        self.db.refresh(loan)
        return loan

    def mark_returned(self, loan: Loan) -> Loan:
        loan.status = LoanStatus.RETURNED
        loan.returned_at = datetime.now()
        self.db.commit()
        self.db.refresh(loan)
        return loan

"""대여 기록 저장소."""

from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.loan import Loan, LoanStatus

LOAN_DAYS = 14


class ActiveLoanExistsError(Exception):
    """DB 의 '책마다 대여중 1건' 유일 인덱스에 걸렸다 — 거의 동시에 두 명이 빌린 경우."""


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

    def add(self, member_id: int, book_id: int) -> Loan:
        now = datetime.now()
        loan = Loan(member_id=member_id, book_id=book_id, status=LoanStatus.BORROWED,
                    borrowed_at=now, due_at=now + timedelta(days=LOAN_DAYS))
        self.db.add(loan)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ActiveLoanExistsError(book_id) from exc
        self.db.refresh(loan)
        return loan

    def mark_returned(self, loan: Loan) -> Loan:
        loan.status = LoanStatus.RETURNED
        loan.returned_at = datetime.now()
        self.db.commit()
        self.db.refresh(loan)
        return loan

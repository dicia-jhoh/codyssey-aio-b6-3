"""모델 관계·삭제 정책 — 서버 없이 임시 SQLite 에 직접 ORM 으로 확인한다.

models/*.py 주석에 적은 정책이 말뿐이 아니라 실제로 지켜지는지 본다:
    회원 → 대여 기록 : RESTRICT (기록 있는 회원은 못 지움)
    회원 → 게시글    : CASCADE  (회원과 함께 지워짐)
    책   → 대여 기록 : CASCADE  (책과 함께 지워짐)
    책마다 대여중은 1건 (부분 유일 인덱스)
"""

import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models  # noqa: F401
from database import Base
from models import Book, Loan, LoanStatus, Member, Post
from repositories.loan_repository import ActiveLoanExistsError, LoanRepository


class RelationshipPolicyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.engine = create_engine(f"sqlite:///{self.tmp / 'm.db'}")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        self.member = Member(username="m1", name="회원", password_hash="x")
        self.book = Book(title="책", author="저자")
        self.db.add_all([self.member, self.book])
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _loan(self, status=LoanStatus.BORROWED, book=None):
        now = datetime.now()
        return Loan(member=self.member, book=book or self.book, status=status,
                    borrowed_at=now, due_at=now + timedelta(days=14))

    def test_back_populates_is_bidirectional(self):
        loan = self._loan()
        self.db.add(loan)
        self.db.commit()
        self.assertIn(loan, self.member.loans)
        self.assertIn(loan, self.book.loans)
        self.assertIs(loan.member, self.member)

    def test_member_with_loans_cannot_be_deleted(self):
        self.db.add(self._loan(LoanStatus.RETURNED))
        self.db.commit()
        self.db.delete(self.member)
        with self.assertRaises(IntegrityError):
            self.db.commit()

    def test_member_delete_cascades_posts(self):
        self.db.add(Post(author=self.member, title="t", content="c"))
        self.db.commit()
        self.db.delete(self.member)
        self.db.commit()
        self.assertEqual(self.db.query(Post).count(), 0)

    def test_book_delete_cascades_loans(self):
        self.db.add(self._loan(LoanStatus.RETURNED))
        self.db.commit()
        self.db.delete(self.book)
        self.db.commit()
        self.assertEqual(self.db.query(Loan).count(), 0)

    def test_only_one_active_loan_per_book(self):
        self.db.add_all([self._loan(LoanStatus.RETURNED), self._loan(LoanStatus.RETURNED),
                         self._loan(LoanStatus.BORROWED)])
        self.db.commit()  # 반납완료는 여러 개여도 된다
        self.db.add(self._loan(LoanStatus.BORROWED))
        with self.assertRaises(IntegrityError):
            self.db.commit()

    def test_repository_turns_race_into_domain_error(self):
        # 서비스의 사전 확인을 건너뛰고 저장소에 바로 두 번 — 동시에 두 요청이 온 상황
        repo = LoanRepository(self.db)
        repo.add(self.member.id, self.book.id)
        with self.assertRaises(ActiveLoanExistsError):
            repo.add(self.member.id, self.book.id)
        self.assertEqual(repo.active_count_for_member(self.member.id), 1)  # 롤백돼서 멀쩡하다


if __name__ == "__main__":
    unittest.main()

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

from sqlalchemy import create_engine, event
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateIndex

import models  # noqa: F401
from database import Base
from models import Book, Loan, LoanStatus, Member, Post
from repositories.book_repository import BookRepository
from repositories.loan_repository import ActiveLoanExistsError, LoanLimitError, LoanRepository
from repositories.member_repository import MemberRepository, UsernameTakenError
from services.auth_service import AuthService
from services.book_service import BookService
from services.errors import FormError, NotFoundError
from services.member_service import MemberService


class _DbCase(unittest.TestCase):
    """임시 SQLite 파일 + 회원 1명 + 책 1권으로 시작하는 공용 준비."""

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


class RelationshipPolicyTest(_DbCase):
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
        repo.add(self.member.id, self.book.id, max_active=3)
        with self.assertRaises(ActiveLoanExistsError):
            repo.add(self.member.id, self.book.id, max_active=3)
        self.assertEqual(repo.active_count_for_member(self.member.id), 1)  # 롤백돼서 멀쩡하다



class OcrFindingTest(_DbCase):
    """OCR 리뷰 1회차 지적을 재현해 고정한 테스트 — 서비스의 사전 확인을 건너뛰어
    "확인과 저장 사이에 다른 요청이 끼어든" 상황을 만든다."""

    def _count_selects(self):
        counter = {"n": 0}

        def on_exec(conn, cursor, statement, *args):
            if statement.lstrip().upper().startswith("SELECT"):
                counter["n"] += 1

        event.listen(self.engine, "before_cursor_execute", on_exec)
        self.addCleanup(event.remove, self.engine, "before_cursor_execute", on_exec)
        return counter

    def test_member_limit_holds_without_service_precheck(self):
        repo = LoanRepository(self.db)
        books = [Book(title=f"b{i}", author="a") for i in range(4)]
        self.db.add_all(books)
        self.db.commit()
        for book in books[:3]:
            repo.add(self.member.id, book.id, max_active=3)
        with self.assertRaises(LoanLimitError):
            repo.add(self.member.id, books[3].id, max_active=3)
        self.assertEqual(repo.active_count_for_member(self.member.id), 3)

    def test_foreign_key_failure_is_not_reported_as_borrowed(self):
        with self.assertRaises(IntegrityError) as ctx:
            LoanRepository(self.db).add(self.member.id, 99999, max_active=3)
        self.assertNotIsInstance(ctx.exception, ActiveLoanExistsError)

    def test_delete_refuses_book_on_loan_atomically(self):
        self.db.add(self._loan(LoanStatus.BORROWED))
        self.db.commit()
        self.assertFalse(BookRepository(self.db).delete_if_not_on_loan(self.book.id))
        self.assertEqual(self.db.query(Loan).count(), 1)  # 대여중 기록이 살아 있다

    def test_book_deleted_by_someone_else_is_404_not_on_loan(self):
        # OCR 2회차: 확인 직후 다른 요청이 먼저 지우면 "대여중이라 못 지움"(409)으로 잘못 답했다
        engine = self.engine

        class _RaceRepo(BookRepository):
            def delete_if_not_on_loan(self, book_id):
                with Session(engine) as other:
                    BookRepository(other).delete_if_not_on_loan(book_id)
                return super().delete_if_not_on_loan(book_id)

        with self.assertRaises(NotFoundError):
            BookService(_RaceRepo(self.db)).delete_book(self.book.id)

    def test_duplicate_username_insert_becomes_form_error(self):
        repo = MemberRepository(self.db)
        repo.add("racer", "먼저 가입", "x")
        with self.assertRaises(UsernameTakenError):
            repo.add("racer", "같은 아이디", "x")
        self.assertEqual(repo.count(), 2)  # 롤백 뒤 세션도 멀쩡하다

        class _RaceRepo(MemberRepository):  # 사전 확인에서는 "없음"으로 보이는 상황
            def get_by_username(self, username):
                return None

        with self.assertRaises(FormError) as ctx:
            AuthService(_RaceRepo(self.db)).signup("racer", "이름", "12345678", "12345678")
        self.assertEqual(ctx.exception.errors["username"], "이미 쓰고 있는 아이디입니다.")

    def test_active_index_keeps_where_on_postgresql(self):
        idx = next(i for i in Loan.__table__.indexes if i.name == "uq_loans_one_active_per_book")
        ddl = str(CreateIndex(idx).compile(dialect=postgresql.dialect()))
        self.assertIn("WHERE status = 'BORROWED'", ddl)

    def test_book_list_does_not_load_history(self):
        self.db.add(self._loan(LoanStatus.RETURNED))
        self.db.commit()
        self.db.expire_all()
        books = BookRepository(self.db).list()
        self.assertIn("loans", sa_inspect(books[0]).unloaded)

    def test_detail_pages_use_constant_queries(self):
        others = [Member(username=f"o{i}", name=f"o{i}", password_hash="x") for i in range(5)]
        books = [Book(title=f"b{i}", author="a") for i in range(5)]
        self.db.add_all(others + books)
        self.db.flush()
        now = datetime.now()
        for i in range(5):
            self.db.add_all([
                Loan(member=others[i], book=self.book, status=LoanStatus.RETURNED,
                     borrowed_at=now, due_at=now),
                Loan(member=self.member, book=books[i], status=LoanStatus.RETURNED,
                     borrowed_at=now, due_at=now),
            ])
        self.db.commit()
        book_id, member_id = self.book.id, self.member.id  # expire 뒤 id 를 읽는 쿼리는 빼고 센다
        self.db.expire_all()
        counter = self._count_selects()
        BookService(BookRepository(self.db)).get_detail(book_id)
        book_queries = counter["n"]
        self.db.expire_all()
        counter["n"] = 0
        MemberService(MemberRepository(self.db)).get_detail(member_id)
        self.assertLessEqual(book_queries, 3)  # 책 1 + 이력 1 + 회원들 1 (이력 수와 무관)
        self.assertLessEqual(counter["n"], 4)  # 회원 1 + 기록 1 + 책들 1 + 글 1


if __name__ == "__main__":
    unittest.main()

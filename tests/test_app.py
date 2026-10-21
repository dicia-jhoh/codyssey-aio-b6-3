"""동아리 책장 전체 흐름 — 실제 서버에 HTTP 로 요청해 과제 요구사항을 하나씩 확인한다.

실행: python -m unittest discover -s tests -v   (가상환경을 켠 상태에서, 프로젝트 폴더에서)
서버는 임시 DB 로 뜨고, 처음 켤 때 seed.py 의 테스트 계정(demo·friend)과 책 4권이 들어간다.
"""

import base64
import json
import re
import sqlite3
import unittest
import uuid
from contextlib import closing

import itsdangerous

from tests.helpers import LiveServer

server = LiveServer()


def setUpModule():
    server.start()


def tearDownModule():
    server.stop()


def _uid() -> str:
    return uuid.uuid4().hex[:8]


def _demo():
    c = server.client()
    c.login("demo", "demo1234")
    return c


def _friend():
    c = server.client()
    c.login("friend", "friend1234")
    return c


def _new_book(client, title: str | None = None) -> int:
    res = client.post("/app/books", {"title": title or f"테스트 책 {_uid()}", "author": "저자"})
    assert res.status == 303, res.status
    return int(re.fullmatch(r"/app/books/(\d+)", res.headers["location"]).group(1))


def _active_loan_id(client, book_id: int) -> int:
    body = client.get(f"/app/books/{book_id}").body
    return int(re.search(r'action="/app/loans/(\d+)/return"', body).group(1))


def _db():
    return closing(sqlite3.connect(server.db_path))


class PublicAndGuardTest(unittest.TestCase):
    """요구사항 2 — 공개/보호 경로, 비로그인이면 로그인 화면으로."""

    def test_public_pages_open_without_login(self):
        c = server.client()
        for path in ("/", "/login", "/signup"):
            self.assertEqual(c.get(path).status, 200, path)

    def test_protected_pages_redirect_to_login_with_next(self):
        c = server.client()
        for path in ("/app", "/app/books", "/app/books/1", "/app/posts", "/app/members/1",
                     "/app/me", "/app/books/new"):
            res = c.get(path)
            self.assertEqual(res.status, 303, path)
            self.assertTrue(res.headers["location"].startswith("/login?next=/app"), path)

    def test_protected_post_is_blocked_and_changes_nothing(self):
        c = server.client()
        res = c.post("/app/books/1/borrow")
        self.assertEqual(res.status, 303)
        self.assertEqual(res.headers["location"], "/login")  # POST 주소로는 돌려보내지 않는다
        with _db() as conn:
            n = conn.execute("SELECT COUNT(*) FROM loans WHERE book_id = 1").fetchone()[0]
        self.assertEqual(n, 0)

    def test_tampered_cookie_is_not_trusted(self):
        c = server.client()
        c.login()
        for cookie in c.cookies:
            cookie.value = cookie.value[:-4] + "AAAA"  # 서명이 깨진 쿠키
        self.assertEqual(c.get("/app").status, 303)


class OcrSecurityTest(unittest.TestCase):
    """OCR 리뷰 1회차 보안 지적 재현 — 고치기 전에는 둘 다 통과(=뚫림)했다."""

    def test_cookie_signed_with_old_public_key_is_rejected(self):
        # 예전 코드의 고정 기본 열쇠로 "1번 회원" 쿠키를 위조해 본다
        signer = itsdangerous.TimestampSigner("dev-only-change-me-club-bookshelf")
        payload = base64.b64encode(json.dumps({"member_id": 1, "member_name": "x"}).encode())
        forged = signer.sign(payload).decode()
        res = server.client().request("GET", "/app", headers={"Cookie": f"club_session={forged}"})
        self.assertEqual(res.status, 303)
        self.assertTrue(res.headers["location"].startswith("/login"))

    def test_cross_site_login_post_is_refused(self):
        c = server.client()
        res = c.post("/login", {"username": "demo", "password": "demo1234"},
                     headers={"Origin": "https://evil.example"})
        self.assertEqual(res.status, 403)
        self.assertIn("다른 사이트에서 보낸 요청은 받지 않습니다.", res.body)
        self.assertEqual(c.get("/app").status, 303)  # 세션이 생기지 않았다
        res = c.post("/signup", {"username": f"u{_uid()}", "name": "a", "password": "12345678",
                                 "password_confirm": "12345678"},
                     headers={"Origin": "null"})
        self.assertEqual(res.status, 403)

    def test_other_scheme_same_host_is_refused(self):
        # OCR 2회차: 예전엔 호스트·포트만 비교해 https 출처가 http 앱에 통과했다
        res = server.client().post("/login", {"username": "demo", "password": "demo1234"},
                                   headers={"Origin": server.base.replace("http://", "https://")})
        self.assertEqual(res.status, 403)

    def test_same_origin_post_still_works(self):
        c = server.client()
        res = c.post("/login", {"username": "demo", "password": "demo1234"},
                     headers={"Origin": server.base})
        self.assertEqual(res.status, 303)


class LoginTest(unittest.TestCase):
    """요구사항 1·3 — 로그인/로그아웃, 성공·실패 표시, 상태에 따른 UI."""

    def test_logged_out_home_shows_login_button_only(self):
        body = server.client().get("/").body
        self.assertIn('href="/login"', body)
        self.assertNotIn("님 환영합니다", body)
        self.assertNotIn("로그아웃", body)
        self.assertNotIn('href="/app/books"', body)  # 핵심 메뉴는 숨긴다

    def test_wrong_password_shows_failure_and_stays_logged_out(self):
        c = server.client()
        res = c.post("/login", {"username": "demo", "password": "wrong-pass"})
        self.assertEqual(res.status, 401)
        self.assertIn("로그인 실패", res.body)
        self.assertIn("아이디 또는 비밀번호가 올바르지 않습니다.", res.body)
        self.assertIn('value="demo"', res.body)  # 아이디는 남겨 둔다
        self.assertEqual(c.get("/app").status, 303)

    def test_unknown_user_gets_same_message(self):
        res = server.client().post("/login", {"username": "nobody", "password": "x" * 8})
        self.assertEqual(res.status, 401)
        self.assertIn("아이디 또는 비밀번호가 올바르지 않습니다.", res.body)

    def test_too_long_password_is_wrong_not_server_error(self):
        res = server.client().post("/login", {"username": "demo", "password": "가" * 30})
        self.assertEqual(res.status, 401)

    def test_login_success_changes_ui(self):
        c = server.client()
        res = c.post("/login", {"username": "demo", "password": "demo1234"})
        self.assertEqual(res.status, 303)
        self.assertEqual(res.headers["location"], "/app")
        dash = c.get("/app").body
        self.assertIn("로그인했습니다. 김코디님 환영합니다!", dash)  # 성공 안내(한 번)
        self.assertIn("<b>김코디</b>님 환영합니다", dash)
        self.assertIn('action="/logout"', dash)
        home = c.get("/").body
        self.assertIn('href="/app/books"', home)
        self.assertNotIn('href="/login"', home)
        self.assertNotIn("로그인했습니다", home)  # flash 는 한 번만

    def test_next_returns_to_requested_page(self):
        c = server.client()
        target = c.get("/app/books?status=available").headers["location"]
        self.assertEqual(target, "/login?next=/app/books%3Fstatus%3Davailable")
        form = c.get(target).body
        self.assertIn('name="next" value="/app/books?status=available"', form)
        res = c.post("/login", {"username": "demo", "password": "demo1234",
                                "next": "/app/books?status=available"})
        self.assertEqual(res.headers["location"], "/app/books?status=available")

    def test_next_to_other_site_is_ignored(self):
        for bad in ("//evil.example", "https://evil.example", "/\\evil.example", "javascript:x"):
            c = server.client()
            res = c.post("/login", {"username": "demo", "password": "demo1234", "next": bad})
            self.assertEqual(res.headers["location"], "/app", bad)

    def test_logout_is_post_and_locks_again(self):
        c = _demo()
        self.assertEqual(c.get("/logout").status, 405)
        res = c.post("/logout")
        self.assertEqual(res.status, 303)
        self.assertEqual(res.headers["location"], "/")
        self.assertIn("로그아웃했습니다.", c.get("/").body)
        self.assertEqual(c.get("/app").status, 303)


class SignupTest(unittest.TestCase):
    """보너스 4 — 회원가입 + bcrypt 해시."""

    def test_signup_logs_in_and_stores_hash_only(self):
        c = server.client()
        username = f"u{_uid()}"
        res = c.post("/signup", {"username": username, "name": "새회원",
                                 "password": "pass-word-1", "password_confirm": "pass-word-1"})
        self.assertEqual(res.status, 303)
        self.assertIn("<b>새회원</b>님 환영합니다", c.get("/app").body)
        with _db() as conn:
            (stored,) = conn.execute("SELECT password_hash FROM members WHERE username = ?",
                                     (username,)).fetchone()
        self.assertTrue(stored.startswith("$2b$"))
        self.assertNotIn("pass-word-1", stored)
        again = server.client()
        self.assertEqual(again.post("/login", {"username": username,
                                               "password": "pass-word-1"}).status, 303)

    def test_signup_validation_messages(self):
        c = server.client()
        res = c.post("/signup", {"username": "demo", "name": "",
                                 "password": "short", "password_confirm": "short"})
        self.assertEqual(res.status, 422)
        self.assertIn("이름을 입력하세요.", res.body)
        self.assertIn("비밀번호는 8자 이상입니다.", res.body)
        res = c.post("/signup", {"username": "demo", "name": "가짜",
                                 "password": "12345678", "password_confirm": "12345678"})
        self.assertIn("이미 쓰고 있는 아이디입니다.", res.body)
        res = c.post("/signup", {"username": f"u{_uid()}", "name": "가",
                                 "password": "12345678", "password_confirm": "87654321"})
        self.assertIn("비밀번호 확인이 일치하지 않습니다.", res.body)
        res = c.post("/signup", {"username": "Bad Name!", "name": "가",
                                 "password": "12345678", "password_confirm": "12345678"})
        self.assertIn("아이디는 영문 소문자·숫자·_ 로 3~20자입니다.", res.body)
        self.assertEqual(c.get("/app").status, 303)  # 실패하면 로그인되지 않는다


class LoanStateTest(unittest.TestCase):
    """요구사항 4·5 — 상태 변경: 대여 가능 → 대여중 → 반납완료, 그리고 규칙 위반."""

    def test_borrow_then_return_shows_before_and_after(self):
        demo = _demo()
        book_id = _new_book(demo)
        before = demo.get(f"/app/books/{book_id}").body
        self.assertIn("대여 가능", before)
        self.assertIn("아직 아무도 빌리지 않았습니다", before)

        res = demo.post(f"/app/books/{book_id}/borrow")
        self.assertEqual((res.status, res.headers["location"]), (303, f"/app/books/{book_id}"))
        during = demo.get(f"/app/books/{book_id}").body
        self.assertIn("빌렸습니다. 반납 기한은", during)
        self.assertIn('<span class="badge busy">대여중</span>', during)
        self.assertIn("김코디</a>님이 빌림", during)
        self.assertIn("반납하기", during)
        self.assertIn(f'href="/app/books/{book_id}"', demo.get("/app").body)  # 내 책장에도

        loan_id = _active_loan_id(demo, book_id)
        res = demo.post(f"/app/loans/{loan_id}/return")
        self.assertEqual(res.status, 303)
        after = demo.get(f"/app/books/{book_id}").body
        self.assertIn("상태: 대여중 → 반납완료", after)
        self.assertIn('<span class="badge ok">대여 가능</span>', after)
        self.assertIn('<span class="badge done">반납완료</span>', after)
        with _db() as conn:
            status, returned = conn.execute(
                "SELECT status, returned_at FROM loans WHERE id = ?", (loan_id,)).fetchone()
        self.assertEqual(status, "RETURNED")
        self.assertIsNotNone(returned)

    def test_cannot_borrow_book_already_on_loan(self):
        demo, friend = _demo(), _friend()
        book_id = _new_book(demo)
        demo.post(f"/app/books/{book_id}/borrow")
        res = friend.post(f"/app/books/{book_id}/borrow")
        self.assertEqual(res.status, 409)
        self.assertIn("이미 대여중입니다", res.body)
        self.assertIn("다른 회원이 빌려 간 책", friend.get(f"/app/books/{book_id}").body)

    def test_only_borrower_can_return_and_only_once(self):
        demo, friend = _demo(), _friend()
        book_id = _new_book(demo)
        demo.post(f"/app/books/{book_id}/borrow")
        loan_id = _active_loan_id(demo, book_id)
        res = friend.post(f"/app/loans/{loan_id}/return")
        self.assertEqual(res.status, 403)
        self.assertIn("빌린 본인만 반납할 수 있습니다.", res.body)
        self.assertEqual(demo.post(f"/app/loans/{loan_id}/return").status, 303)
        res = demo.post(f"/app/loans/{loan_id}/return")
        self.assertEqual(res.status, 409)
        self.assertIn("이미 반납했습니다", res.body)

    def test_borrow_limit_three(self):
        c = server.client()
        c.post("/signup", {"username": f"u{_uid()}", "name": "욕심쟁이",
                           "password": "12345678", "password_confirm": "12345678"})
        books = [_new_book(c) for _ in range(4)]
        for book_id in books[:3]:
            self.assertEqual(c.post(f"/app/books/{book_id}/borrow").status, 303)
        res = c.post(f"/app/books/{books[3]}/borrow")
        self.assertEqual(res.status, 409)
        self.assertIn("3권까지", res.body)

    def test_book_on_loan_cannot_be_deleted_but_returned_one_can(self):
        demo = _demo()
        book_id = _new_book(demo)
        demo.post(f"/app/books/{book_id}/borrow")
        res = demo.post(f"/app/books/{book_id}/delete")
        self.assertEqual(res.status, 409)
        self.assertIn("대여중이라 삭제할 수 없습니다", res.body)
        demo.post(f"/app/loans/{_active_loan_id(demo, book_id)}/return")
        self.assertEqual(demo.post(f"/app/books/{book_id}/delete").status, 303)
        self.assertEqual(demo.get(f"/app/books/{book_id}").status, 404)
        with _db() as conn:  # cascade: 반납된 기록도 같이 지워졌다
            n = conn.execute("SELECT COUNT(*) FROM loans WHERE book_id = ?", (book_id,)).fetchone()
        self.assertEqual(n[0], 0)

    def test_missing_book_and_loan(self):
        demo = _demo()
        for res in (demo.get("/app/books/99999"), demo.post("/app/books/99999/borrow"),
                    demo.post("/app/loans/99999/return")):
            self.assertEqual(res.status, 404)
            self.assertIn("해당 데이터를 찾을 수 없습니다", res.body)


class RelationTest(unittest.TestCase):
    """요구사항 4 — 연관관계 데이터가 화면에 함께 나온다(seed 데이터 기준)."""

    def test_member_detail_lists_loans_and_posts(self):
        demo = _demo()
        res = demo.get("/app/me")
        self.assertEqual(res.status, 303)
        body = demo.get(res.headers["location"]).body
        self.assertIn("김코디", body)
        self.assertIn("알고리즘 산책", body)  # Member.loans
        self.assertIn("동아리 책장 이용 안내", body)  # Member.posts

    def test_book_detail_shows_borrower_from_relation(self):
        body = _demo().get("/app/books/2").body  # seed: 이세이가 빌린 「SQL 은 표로 생각한다」
        self.assertIn("SQL 은 표로 생각한다", body)
        self.assertIn("이세이</a>님이 빌림", body)
        self.assertIn('<span class="badge late">연체</span>', body)

    def test_post_shows_author_member(self):
        demo = _demo()
        res = demo.post("/app/posts", {"title": f"관계 {_uid()}", "content": "내용"})
        body = demo.get(res.headers["location"]).body
        self.assertRegex(body, r'href="/app/members/\d+">김코디</a>')


class PostOwnershipTest(unittest.TestCase):
    """B6-2 게시판 + 작성자 본인만 수정·삭제."""

    def test_only_author_can_edit_or_delete(self):
        demo, friend = _demo(), _friend()
        res = demo.post("/app/posts", {"title": f"내 글 {_uid()}", "content": "본문"})
        post_id = int(res.headers["location"].rsplit("/", 1)[1])
        self.assertNotIn("✏️ 수정", friend.get(f"/app/posts/{post_id}").body)
        self.assertEqual(friend.get(f"/app/posts/{post_id}/edit").status, 403)
        self.assertEqual(friend.post(f"/app/posts/{post_id}/edit",
                                     {"title": "탈취", "content": "x"}).status, 403)
        self.assertEqual(friend.post(f"/app/posts/{post_id}/delete").status, 403)
        self.assertEqual(demo.post(f"/app/posts/{post_id}/edit",
                                   {"title": "고침", "content": "x"}).status, 303)
        self.assertEqual(demo.post(f"/app/posts/{post_id}/delete").status, 303)
        self.assertEqual(demo.get(f"/app/posts/{post_id}").status, 404)

    def test_blank_post_is_not_saved(self):
        res = _demo().post("/app/posts", {"title": " ", "content": ""})
        self.assertEqual(res.status, 422)
        self.assertIn("제목을 입력하세요.", res.body)
        self.assertIn("내용을 입력하세요.", res.body)


class SearchFilterTest(unittest.TestCase):
    """보너스 2 — 검색·상태 필터(쿼리 파라미터 → 동적 쿼리)."""

    def test_book_keyword_matches_title_or_author(self):
        demo = _demo()
        body = demo.get("/app/books?q=네트워크").body
        self.assertIn("그림으로 보는 네트워크", body)
        self.assertNotIn("알고리즘 산책", body)
        self.assertIn("알고리즘 산책", demo.get("/app/books?q=정순서").body)  # 저자로

    def test_status_filter(self):
        demo = _demo()
        borrowed = demo.get("/app/books?status=borrowed").body
        self.assertIn("SQL 은 표로 생각한다", borrowed)
        self.assertNotIn("그림으로 보는 네트워크", borrowed)
        available = demo.get("/app/books?status=available").body
        self.assertNotIn("SQL 은 표로 생각한다", available)
        self.assertIn("그림으로 보는 네트워크", available)
        self.assertIn("그림으로 보는 네트워크", demo.get("/app/books?status=zzz").body)  # 모르는 값 = 전체


class ErrorPageTest(unittest.TestCase):
    """보너스 1 — 실패 상황을 같은 화면으로(전역 예외 처리기)."""

    def test_unknown_path_is_404_page_with_login_state(self):
        res = _demo().get("/no-such-page")
        self.assertEqual(res.status, 404)
        self.assertIn("해당 데이터를 찾을 수 없습니다", res.body)
        self.assertIn("<b>김코디</b>님 환영합니다", res.body)


if __name__ == "__main__":
    unittest.main()

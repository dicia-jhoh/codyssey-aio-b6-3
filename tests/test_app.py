"""게시판 전체 흐름 — 실제 서버에 HTTP 로 요청해 과제 요구사항을 하나씩 확인한다.

실행: python -m unittest discover -s tests -v   (가상환경을 켠 상태에서, 프로젝트 폴더에서)
"""

import re
import sqlite3
import unittest
import uuid
from contextlib import closing

from tests.helpers import LiveServer

server = LiveServer()


def setUpModule():
    server.start()


def tearDownModule():
    server.stop()


def _unique(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def _create(title: str, author: str = "민수", content: str = "본문입니다") -> int:
    """글 하나를 만들고 새 글 번호를 돌려준다(303 Location 에서 꺼낸다)."""
    res = server.post("/posts", {"title": title, "author": author, "content": content})
    assert res.status == 303, res.status
    match = re.fullmatch(r"/posts/(\d+)\?done=created", res.headers["location"])
    assert match, res.headers["location"]
    return int(match.group(1))


class HomeTest(unittest.TestCase):
    def test_home_explains_app_and_links_to_list_and_new(self):
        res = server.get("/")
        self.assertEqual(res.status, 200)
        self.assertIn("동네 소식을 글로 남기는 게시판입니다", res.body)
        self.assertIn('href="/posts"', res.body)
        self.assertIn('href="/posts/new"', res.body)


class CrudTest(unittest.TestCase):
    def test_create_redirects_303_then_detail_shows_every_field(self):
        title = _unique("첫 글")
        post_id = _create(title, author="지영", content="안녕하세요\n두 번째 줄")
        res = server.get(f"/posts/{post_id}?done=created")
        self.assertEqual(res.status, 200)
        for text in (title, "지영", "안녕하세요\n두 번째 줄", "작성일시", "수정일시",
                     "새 글을 저장했습니다"):
            self.assertIn(text, res.body)
        # 상세 화면에 수정 링크·삭제 버튼(POST 폼)·목록 링크가 있다
        self.assertIn(f'href="/posts/{post_id}/edit"', res.body)
        self.assertIn(f'action="/posts/{post_id}/delete"', res.body)
        self.assertIn('href="/posts"', res.body)

    def test_list_shows_created_post_with_detail_link(self):
        title = _unique("목록용")
        post_id = _create(title)
        res = server.get("/posts")
        self.assertEqual(res.status, 200)
        self.assertIn(title, res.body)
        self.assertIn(f'href="/posts/{post_id}"', res.body)

    def test_refresh_after_create_does_not_duplicate(self):
        title = _unique("새로고침")
        post_id = _create(title)
        # PRG: 브라우저의 F5 는 마지막 요청(= 리다이렉트된 GET)만 다시 보낸다
        for _ in range(3):
            self.assertEqual(server.get(f"/posts/{post_id}?done=created").status, 200)
        self.assertEqual(server.get("/posts").body.count(title), 1)

    def test_update_redirects_and_changes_detail(self):
        post_id = _create(_unique("고치기 전"))
        new_title = _unique("고친 뒤")
        res = server.post(f"/posts/{post_id}/edit",
                          {"title": new_title, "author": "민수", "content": "새 내용"})
        self.assertEqual(res.status, 303)
        self.assertEqual(res.headers["location"], f"/posts/{post_id}?done=updated")
        detail = server.get(f"/posts/{post_id}").body
        self.assertIn(new_title, detail)
        self.assertIn("새 내용", detail)

    def test_edit_form_is_prefilled_with_cancel_link(self):
        title = _unique("미리 채움")
        post_id = _create(title, content="원래 내용")
        res = server.get(f"/posts/{post_id}/edit")
        self.assertEqual(res.status, 200)
        self.assertIn(f'value="{title}"', res.body)
        self.assertIn("원래 내용", res.body)
        self.assertIn(f'href="/posts/{post_id}"', res.body)  # 취소
        self.assertIn(f'action="/posts/{post_id}/edit"', res.body)
        self.assertIn('method="post"', res.body)

    def test_delete_is_post_and_redirects_to_list(self):
        title = _unique("지울 글")
        post_id = _create(title)
        res = server.post(f"/posts/{post_id}/delete")
        self.assertEqual(res.status, 303)
        self.assertEqual(res.headers["location"], "/posts?done=deleted")
        listing = server.get("/posts?done=deleted").body
        self.assertNotIn(title, listing)
        self.assertIn("글을 삭제했습니다", listing)
        self.assertEqual(server.get(f"/posts/{post_id}").status, 404)

    def test_delete_by_get_is_refused(self):
        post_id = _create(_unique("GET 으로 못 지움"))
        self.assertEqual(server.get(f"/posts/{post_id}/delete").status, 405)
        self.assertEqual(server.get(f"/posts/{post_id}").status, 200)

    def test_new_form_has_inputs_save_and_cancel(self):
        res = server.get("/posts/new")
        self.assertEqual(res.status, 200)
        for text in ('name="title"', 'name="author"', "<textarea", 'type="submit"',
                     'action="/posts"', 'method="post"', ">취소<"):
            self.assertIn(text, res.body)


class NotFoundTest(unittest.TestCase):
    def test_missing_id_shows_not_found_page_on_every_route(self):
        missing = 999_999
        cases = [
            server.get(f"/posts/{missing}"),
            server.get(f"/posts/{missing}/edit"),
            server.post(f"/posts/{missing}/edit", {"title": "a", "author": "b", "content": "c"}),
            server.post(f"/posts/{missing}/delete"),
        ]
        for res in cases:
            self.assertEqual(res.status, 404)
            self.assertIn("해당 데이터를 찾을 수 없습니다", res.body)
            self.assertIn(f"{missing}번 글을 찾을 수 없습니다", res.body)

    def test_unknown_path_uses_same_page(self):
        res = server.get("/posts/abc")
        self.assertEqual(res.status, 404)
        self.assertIn("해당 데이터를 찾을 수 없습니다", res.body)


class ValidationTest(unittest.TestCase):
    """보너스 2 — 필수값이 비면 저장하지 않고 안내 문구를 보여 준다."""

    def test_blank_fields_are_not_saved_and_messages_shown(self):
        before = server.get("/posts").body.count("상세보기")
        res = server.post("/posts", {"title": "   ", "author": "", "content": "내용만 있음"})
        self.assertEqual(res.status, 422)
        self.assertIn("제목을 입력하세요.", res.body)
        self.assertIn("작성자를 입력하세요.", res.body)
        self.assertNotIn("내용을 입력하세요.", res.body)
        self.assertIn("내용만 있음", res.body)  # 친 내용은 지워지지 않는다
        self.assertEqual(server.get("/posts").body.count("상세보기"), before)

    def test_missing_form_fields_get_same_messages_not_json(self):
        res = server.post("/posts", {})
        self.assertEqual(res.status, 422)
        self.assertIn("제목을 입력하세요.", res.body)

    def test_too_long_title_is_rejected(self):
        res = server.post("/posts", {"title": "가" * 101, "author": "a", "content": "c"})
        self.assertEqual(res.status, 422)
        self.assertIn("제목은 100자 이하로 입력하세요.", res.body)

    def test_blank_update_keeps_old_value(self):
        title = _unique("그대로")
        post_id = _create(title)
        res = server.post(f"/posts/{post_id}/edit", {"title": "", "author": "a", "content": "c"})
        self.assertEqual(res.status, 422)
        self.assertIn(title, server.get(f"/posts/{post_id}").body)


class SearchTest(unittest.TestCase):
    """보너스 1 — GET /posts?q=검색어 로 제목·내용을 LIKE 검색한다."""

    def test_search_filters_by_title_or_content(self):
        tag = uuid.uuid4().hex[:8]
        hit_title = _create(f"검색-{tag}-제목")
        hit_body = _create(_unique("본문 검색"), content=f"여기 {tag} 있음")
        miss = _create(_unique("관계없음"))
        res = server.get(f"/posts?q={tag}")
        self.assertIn(f'href="/posts/{hit_title}"', res.body)
        self.assertIn(f'href="/posts/{hit_body}"', res.body)
        self.assertNotIn(f'href="/posts/{miss}"', res.body)
        self.assertIn("검색 결과 2건", res.body)

    def test_percent_sign_is_literal_not_wildcard(self):
        tag = uuid.uuid4().hex[:8]
        with_pct = _create(f"{tag} 100% 완료")
        without = _create(f"{tag} 100 완료")
        res = server.get("/posts?q=" + "100%25")  # %25 = 글자 %
        self.assertIn(f'href="/posts/{with_pct}"', res.body)
        self.assertNotIn(f'href="/posts/{without}"', res.body)


class StorageTest(unittest.TestCase):
    def test_rows_are_in_sqlite_file(self):
        title = _unique("DB 확인")
        post_id = _create(title, author="DB")
        with closing(sqlite3.connect(server.db_path)) as conn:  # with 만으로는 안 닫힌다
            row = conn.execute(
                "SELECT title, author FROM posts WHERE id = ?", (post_id,)
            ).fetchone()
        self.assertEqual(row, (title, "DB"))

    def test_html_in_input_is_escaped(self):
        post_id = _create("<script>alert(1)</script>")
        body = server.get(f"/posts/{post_id}").body
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;", body)


if __name__ == "__main__":
    unittest.main()

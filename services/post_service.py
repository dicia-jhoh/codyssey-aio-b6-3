"""게시글 서비스 — 검증하고, 저장소를 부르고, ORM 객체를 PostOut(DTO)으로 바꿔 돌려준다.

라우터는 이 클래스만 알고 SQLAlchemy 는 모른다. 그래서 저장 방식을 바꿔도 라우터는
그대로다(레이어 분리).
"""

from fastapi import Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session

from database import get_db
from models.post import Post
from repositories.post_repository import PostRepository
from schemas.post import PostIn, PostOut


class PostNotFoundError(Exception):
    """없는 번호의 글을 찾았다 — 라우터가 '찾을 수 없습니다' 화면으로 바꾼다."""

    def __init__(self, post_id: int) -> None:
        super().__init__(f"post {post_id} not found")
        self.post_id = post_id


class PostValidationError(Exception):
    """필수값이 비었거나 너무 길다 — errors = {필드: 안내 문구}, values = 사용자가 친 값."""

    def __init__(self, errors: dict[str, str], values: dict[str, str]) -> None:
        super().__init__("; ".join(errors.values()))
        self.errors = errors
        self.values = values


class PostService:
    def __init__(self, repo: PostRepository) -> None:
        self.repo = repo

    # --- 읽기 -------------------------------------------------------------
    def list_posts(self, keyword: str | None = None) -> list[PostOut]:
        keyword = (keyword or "").strip() or None
        return [PostOut.model_validate(p) for p in self.repo.list(keyword)]

    def recent_posts(self, limit: int = 3) -> list[PostOut]:
        return [PostOut.model_validate(p) for p in self.repo.list(limit=limit)]

    def get_post(self, post_id: int) -> PostOut:
        return PostOut.model_validate(self._get_or_raise(post_id))

    # --- 쓰기 -------------------------------------------------------------
    def create_post(self, title: str, author: str, content: str) -> PostOut:
        data = self._validate(title, author, content)
        post = self.repo.add(data.title, data.author, data.content)
        return PostOut.model_validate(post)

    def update_post(self, post_id: int, title: str, author: str, content: str) -> PostOut:
        post = self._get_or_raise(post_id)  # 없는 글이면 검증보다 먼저 404
        data = self._validate(title, author, content)
        post = self.repo.update(post, data.title, data.author, data.content)
        return PostOut.model_validate(post)

    def delete_post(self, post_id: int) -> None:
        self.repo.delete(self._get_or_raise(post_id))

    # --- 내부 -------------------------------------------------------------
    def _get_or_raise(self, post_id: int) -> Post:
        post = self.repo.get(post_id)
        if post is None:
            raise PostNotFoundError(post_id)
        return post

    @staticmethod
    def _validate(title: str, author: str, content: str) -> PostIn:
        values = {"title": title, "author": author, "content": content}
        try:
            return PostIn(**values)
        except ValidationError as exc:
            errors = {str(e["loc"][0]): str(e["ctx"]["error"]) for e in exc.errors()}
            raise PostValidationError(errors, values) from exc


def get_post_service(db: Session = Depends(get_db)) -> PostService:
    """요청마다 Session → 저장소 → 서비스를 조립한다. 라우터는 Depends 로 이걸 받는다."""
    return PostService(PostRepository(db))

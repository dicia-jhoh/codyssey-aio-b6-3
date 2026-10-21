"""게시글 서비스 — B6-2 와 같은 CRUD 에 "작성자 본인만 수정·삭제" 규칙을 더했다."""

from fastapi import Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session

from database import get_db
from models.post import Post
from repositories.post_repository import PostRepository
from schemas.common import error_messages
from schemas.post import PostIn, PostOut
from services.errors import FormError, ForbiddenError, NotFoundError


class PostService:
    def __init__(self, repo: PostRepository) -> None:
        self.repo = repo

    def list_posts(self, keyword: str | None = None) -> list[PostOut]:
        keyword = (keyword or "").strip() or None
        return [PostOut.of(p) for p in self.repo.list(keyword)]

    def recent_posts(self, limit: int = 3) -> list[PostOut]:
        return [PostOut.of(p) for p in self.repo.list(limit=limit)]

    def get_post(self, post_id: int) -> PostOut:
        return PostOut.of(self._get_or_raise(post_id))

    def get_own_post(self, member_id: int, post_id: int) -> PostOut:
        return PostOut.of(self._get_own_or_raise(member_id, post_id))

    def create_post(self, author_id: int, title: str, content: str) -> PostOut:
        data = self._validate(title, content)
        return PostOut.of(self.repo.add(author_id, data.title, data.content))

    def update_post(self, member_id: int, post_id: int, title: str, content: str) -> PostOut:
        post = self._get_own_or_raise(member_id, post_id)  # 없거나 남의 글이면 검증보다 먼저
        data = self._validate(title, content)
        return PostOut.of(self.repo.update(post, data.title, data.content))

    def delete_post(self, member_id: int, post_id: int) -> None:
        self.repo.delete(self._get_own_or_raise(member_id, post_id))

    def _get_or_raise(self, post_id: int) -> Post:
        post = self.repo.get(post_id)
        if post is None:
            raise NotFoundError(f"{post_id}번 글을 찾을 수 없습니다.")
        return post

    def _get_own_or_raise(self, member_id: int, post_id: int) -> Post:
        post = self._get_or_raise(post_id)
        if post.author_id != member_id:
            raise ForbiddenError("내가 쓴 글만 고치거나 지울 수 있습니다.")
        return post

    @staticmethod
    def _validate(title: str, content: str) -> PostIn:
        try:
            return PostIn(title=title, content=content)
        except ValidationError as exc:
            raise FormError(error_messages(exc), {"title": title, "content": content}) from exc


def get_post_service(db: Session = Depends(get_db)) -> PostService:
    return PostService(PostRepository(db))

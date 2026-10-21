"""게시글 저장소 — B6-2 와 같고, 작성자가 회원 번호(author_id)로 바뀌었다."""

# 클래스 안에 list() 메서드가 있어 3.13 이하에서는 list[int] 주석이 그 메서드를 가리킨다 — 주석을 문자열로 미뤄 피한다
from __future__ import annotations

from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from models.post import Post


class PostRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, keyword: str | None = None, limit: int | None = None) -> list[Post]:
        """최신 글이 위로. keyword 가 있으면 제목이나 내용에 그 글자가 들어간 글만(LIKE)."""
        stmt = select(Post).options(selectinload(Post.author)).order_by(Post.id.desc())
        if keyword:
            # autoescape=True — 검색어의 % _ 를 와일드카드가 아니라 글자 그대로 찾는다.
            stmt = stmt.where(
                or_(
                    Post.title.contains(keyword, autoescape=True),
                    Post.content.contains(keyword, autoescape=True),
                )
            )
        if limit is not None:
            stmt = stmt.limit(limit)
        return list(self.db.scalars(stmt))

    def get(self, post_id: int) -> Post | None:
        return self.db.get(Post, post_id)

    def add(self, author_id: int, title: str, content: str) -> Post:
        now = datetime.now()  # 새 글은 작성일시 = 수정일시(같은 순간)로 시작한다
        post = Post(author_id=author_id, title=title, content=content,
                    created_at=now, updated_at=now)
        self.db.add(post)
        self.db.commit()
        self.db.refresh(post)
        return post

    def update(self, post: Post, title: str, content: str) -> Post:
        post.title = title
        post.content = content
        self.db.commit()
        self.db.refresh(post)
        return post

    def delete(self, post: Post) -> None:
        self.db.delete(post)
        self.db.commit()

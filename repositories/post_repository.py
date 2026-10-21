"""게시글 저장소 — SQLAlchemy Session 으로 posts 테이블을 읽고 쓴다.

여기에는 "어떻게 저장하나"만 있다. "무엇을 저장해도 되나"(검증)는 서비스가 정한다.
"""

from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from models.post import Post


class PostRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, keyword: str | None = None, limit: int | None = None) -> list[Post]:
        """최신 글이 위로. keyword 가 있으면 제목이나 내용에 그 글자가 들어간 글만(LIKE)."""
        stmt = select(Post).order_by(Post.id.desc())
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

    def add(self, title: str, author: str, content: str) -> Post:
        now = datetime.now()  # 새 글은 작성일시 = 수정일시(같은 순간)로 시작한다
        post = Post(title=title, author=author, content=content, created_at=now, updated_at=now)
        self.db.add(post)
        self.db.commit()
        self.db.refresh(post)
        return post

    def update(self, post: Post, title: str, author: str, content: str) -> Post:
        post.title = title
        post.author = author
        post.content = content
        self.db.commit()
        self.db.refresh(post)
        return post

    def delete(self, post: Post) -> None:
        self.db.delete(post)
        self.db.commit()

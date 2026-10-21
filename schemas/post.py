"""게시글 입력(PostIn)·출력(PostOut). B6-2 에서 작성자 칸이 "회원"으로 바뀌었다."""

from datetime import datetime

from pydantic import BaseModel, field_validator

from models.post import Post, TITLE_MAX
from schemas.common import clean


class PostIn(BaseModel):
    title: str
    content: str

    @field_validator("title")
    @classmethod
    def _title(cls, v: str) -> str:
        return clean(v, required_msg="제목을 입력하세요.", max_len=TITLE_MAX,
                     too_long_msg=f"제목은 {TITLE_MAX}자 이하로 입력하세요.")

    @field_validator("content")
    @classmethod
    def _content(cls, v: str) -> str:
        return clean(v, required_msg="내용을 입력하세요.")


class PostOut(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    author_name: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def of(cls, post: Post) -> "PostOut":
        # post.author 는 관계(N:1)로 DB 에서 같이 읽어 온 작성자 회원이다.
        return cls(id=post.id, title=post.title, content=post.content,
                   author_id=post.author_id, author_name=post.author.name,
                   created_at=post.created_at, updated_at=post.updated_at)

"""게시글 모델 — posts 테이블 한 줄 = Post 객체 하나.

필드 6개(id·제목·작성자·내용·작성일시·수정일시). 다른 모델과의 관계는 두지 않는다
(과제 제약: 연관관계는 다음 미션 B6-3 에서 다룬다).
"""

from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

TITLE_MAX = 100
AUTHOR_MAX = 30


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(TITLE_MAX))
    author: Mapped[str] = mapped_column(String(AUTHOR_MAX))
    content: Mapped[str] = mapped_column(Text)
    # 시각은 파이썬이 채운다(DB 함수 대신) — 화면에 보이는 시각과 저장된 시각이 같은 시계에서 나온다.
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now
    )

    def __repr__(self) -> str:
        return f"Post(id={self.id!r}, title={self.title!r})"

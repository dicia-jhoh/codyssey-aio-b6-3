"""게시글 입력(PostIn)·출력(PostOut) 스키마.

- PostIn  = 폼에서 들어온 값. 앞뒤 공백을 지우고 필수값·길이를 검사한다(보너스 2).
- PostOut = 화면에 내보낼 값. ORM 객체를 그대로 템플릿에 넘기지 않고 이 상자로 옮겨 담는다
  (과제 권장 사항) — 세션이 닫힌 뒤 지연 로딩이 터지거나 DB 내부 필드가 새는 일을 막는다.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator

from models.post import AUTHOR_MAX, TITLE_MAX

# 필드별 안내 문구 — 조사(을/를, 은/는)가 이름마다 달라서 문장째 적는다.
REQUIRED_MSG = {
    "title": "제목을 입력하세요.",
    "author": "작성자를 입력하세요.",
    "content": "내용을 입력하세요.",
}
TOO_LONG_MSG = {
    "title": f"제목은 {TITLE_MAX}자 이하로 입력하세요.",
    "author": f"작성자는 {AUTHOR_MAX}자 이하로 입력하세요.",
}
_MAX_LEN = {"title": TITLE_MAX, "author": AUTHOR_MAX}


class PostIn(BaseModel):
    title: str
    author: str
    content: str

    @field_validator("title", "author", "content")
    @classmethod
    def _required_and_short(cls, value: str, info) -> str:
        value = value.strip()
        name = info.field_name
        if not value:
            raise ValueError(REQUIRED_MSG[name])
        limit = _MAX_LEN.get(name)
        if limit is not None and len(value) > limit:
            raise ValueError(TOO_LONG_MSG[name])
        return value


class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    content: str
    created_at: datetime
    updated_at: datetime

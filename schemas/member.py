"""회원 입력(SignupIn)·출력(MemberOut, MemberDetail)."""

import re

from pydantic import BaseModel, ConfigDict, ValidationInfo, field_validator

from models.member import NAME_MAX, USERNAME_MAX
from schemas.common import clean
from schemas.loan import LoanOut
from schemas.post import PostOut

USERNAME_RE = re.compile(r"[a-z0-9_]{3,20}")
PASSWORD_MIN = 8
PASSWORD_MAX_BYTES = 72  # bcrypt 는 72바이트까지만 읽는다(넘으면 bcrypt 5 가 오류를 낸다)


class SignupIn(BaseModel):
    username: str
    name: str
    password: str
    password_confirm: str

    @field_validator("username")
    @classmethod
    def _username(cls, v: str) -> str:
        v = clean(v.lower(), required_msg="아이디를 입력하세요.")
        if not USERNAME_RE.fullmatch(v):
            raise ValueError(f"아이디는 영문 소문자·숫자·_ 로 3~{USERNAME_MAX}자입니다.")
        return v

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        return clean(v, required_msg="이름을 입력하세요.", max_len=NAME_MAX,
                     too_long_msg=f"이름은 {NAME_MAX}자 이하로 입력하세요.")

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        if len(v) < PASSWORD_MIN:
            raise ValueError(f"비밀번호는 {PASSWORD_MIN}자 이상입니다.")
        if len(v.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ValueError(f"비밀번호는 {PASSWORD_MAX_BYTES}바이트(영문 기준 72자) 이하입니다.")
        return v

    @field_validator("password_confirm")
    @classmethod
    def _confirm(cls, v: str, info: ValidationInfo) -> str:
        # 필드는 선언 순서대로 검사되므로 여기서는 password 가 이미 info.data 에 있다
        # (password 자체가 틀렸으면 없다 — 그때는 password 칸 문구만 보여 준다).
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("비밀번호 확인이 일치하지 않습니다.")
        return v


class MemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    name: str


class MemberDetail(BaseModel):
    """회원 상세 화면 — 회원 한 명 + 관계로 딸린 대여 기록·게시글(1:N 두 개)."""

    member: MemberOut
    loans: list[LoanOut]
    posts: list[PostOut]

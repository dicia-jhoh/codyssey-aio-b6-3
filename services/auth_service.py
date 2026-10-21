"""인증 서비스 — 로그인 확인(authenticate)과 회원가입(signup)."""

from fastapi import Depends
from pydantic import ValidationError
from sqlalchemy.orm import Session

from auth.security import hash_password, verify_password
from database import get_db
from repositories.member_repository import MemberRepository, UsernameTakenError
from schemas.common import error_messages
from schemas.member import MemberOut, SignupIn
from services.errors import FormError


class AuthService:
    def __init__(self, members: MemberRepository) -> None:
        self.members = members

    def authenticate(self, username: str, password: str) -> MemberOut | None:
        """아이디·비밀번호가 맞으면 회원, 아니면 None. 어느 쪽이 틀렸는지는 알려 주지 않는다."""
        member = self.members.get_by_username(username.strip().lower())
        if member is None or not verify_password(password, member.password_hash):
            return None
        return MemberOut.model_validate(member)

    def signup(self, username: str, name: str, password: str, password_confirm: str) -> MemberOut:
        values = {"username": username, "name": name}  # 비밀번호는 화면에 되돌려 주지 않는다
        try:
            data = SignupIn(username=username, name=name, password=password,
                            password_confirm=password_confirm)
        except ValidationError as exc:
            raise FormError(error_messages(exc), values) from exc
        taken = FormError({"username": "이미 쓰고 있는 아이디입니다."}, values)
        if self.members.get_by_username(data.username) is not None:
            raise taken
        try:
            member = self.members.add(data.username, data.name, hash_password(data.password))
        except UsernameTakenError as exc:  # 위 확인 직후 다른 요청이 같은 아이디로 먼저 가입
            raise taken from exc
        return MemberOut.model_validate(member)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(MemberRepository(db))

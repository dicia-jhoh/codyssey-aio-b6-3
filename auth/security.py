"""비밀번호 해시 — bcrypt. 원문은 저장하지 않고, 같은 비밀번호라도 매번 다른 소금(salt)을 친다."""

import bcrypt

BCRYPT_MAX_BYTES = 72


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    raw = password.encode("utf-8")
    # bcrypt 5 는 72바이트를 넘으면 비교 대신 ValueError 를 낸다. 가입 때 72바이트 이하만
    # 받으므로 더 긴 입력은 맞을 수가 없다 — 오류(500) 대신 "틀림"으로 답한다.
    if len(raw) > BCRYPT_MAX_BYTES:
        return False
    return bcrypt.checkpw(raw, password_hash.encode("ascii"))

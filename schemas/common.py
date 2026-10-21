"""입력 스키마 공용 도구 — 앞뒤 공백 제거 + 필수값 + 최대 길이를 한국어 문구로 검사한다."""

from pydantic import ValidationError


def clean(value: str, *, required_msg: str, max_len: int | None = None,
          too_long_msg: str = "") -> str:
    value = value.strip()
    if not value:
        raise ValueError(required_msg)
    if max_len is not None and len(value) > max_len:
        raise ValueError(too_long_msg)
    return value


def error_messages(exc: ValidationError) -> dict[str, str]:
    """Pydantic 오류 → {필드: 우리가 쓴 안내 문구}. 필드마다 첫 문구만 남긴다."""
    out: dict[str, str] = {}
    for err in exc.errors():
        field = str(err["loc"][0]) if err["loc"] else "_"
        msg = str(err["ctx"]["error"]) if "ctx" in err and "error" in err["ctx"] else err["msg"]
        out.setdefault(field, msg)
    return out

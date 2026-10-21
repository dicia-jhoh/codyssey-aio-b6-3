"""서비스가 던지는 실패들 — main.py 의 전역 예외 처리기가 같은 모양의 안내 화면으로 바꾼다.

라우터마다 try/except 를 두지 않아도 "없는 데이터·남의 것·규칙 위반"이 늘 같은 방식으로
사용자에게 보인다(보너스 1: 전역 예외 처리).
"""


class AppError(Exception):
    status_code = 400
    title = "요청을 처리할 수 없습니다"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404
    title = "해당 데이터를 찾을 수 없습니다"


class ForbiddenError(AppError):
    status_code = 403
    title = "권한이 없습니다"


class BusinessRuleError(AppError):
    """지금 상태에서는 할 수 없는 일 — 이미 대여중인 책 빌리기, 이미 반납한 책 반납 등."""

    status_code = 409
    title = "지금은 할 수 없는 작업입니다"


class FormError(Exception):
    """폼 입력이 틀렸다 — 화면을 다시 그려야 하므로 전역 처리기가 아니라 라우터가 잡는다."""

    def __init__(self, errors: dict[str, str], values: dict[str, str]) -> None:
        super().__init__("; ".join(errors.values()))
        self.errors = errors
        self.values = values

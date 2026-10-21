"""저장소(Repository) — DB 에 읽고 쓰는 코드만 둔다. 화면·규칙은 모른다."""

from repositories.post_repository import PostRepository

__all__ = ["PostRepository"]

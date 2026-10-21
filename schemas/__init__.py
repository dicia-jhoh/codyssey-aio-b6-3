"""Pydantic 스키마 — 라우터·템플릿이 ORM 객체 대신 주고받는 데이터 상자(DTO)."""

from schemas.post import PostIn, PostOut

__all__ = ["PostIn", "PostOut"]

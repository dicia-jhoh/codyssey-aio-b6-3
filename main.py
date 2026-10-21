"""앱 시작점 — `uvicorn main:app` 이 이 파일의 app 을 띄운다.

여기서 하는 일은 조립뿐이다: 테이블 만들기 → 라우터 붙이기 → 실패 화면 처리기 등록.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException

import models  # noqa: F401 — 모델 클래스를 import 해야 Base.metadata 에 테이블이 등록된다
from database import Base, engine
from routers import home, posts
from services.post_service import PostNotFoundError
from templating import templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 서버가 켜질 때 한 번 — database.db 와 posts 테이블이 없으면 만든다(있으면 그대로 둔다).
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="동네 게시판", lifespan=lifespan)
app.include_router(home.router)
app.include_router(posts.router)


def _not_found_page(request: Request, message: str):
    return templates.TemplateResponse(
        request, "not_found.html", {"message": message}, status_code=404
    )


@app.exception_handler(PostNotFoundError)
async def post_not_found(request: Request, exc: PostNotFoundError):
    # 상세·수정·삭제 어느 경로든 없는 번호면 같은 안내 화면(404)으로 모은다.
    return _not_found_page(request, f"{exc.post_id}번 글을 찾을 수 없습니다.")


@app.exception_handler(StarletteHTTPException)
async def page_not_found(request: Request, exc: StarletteHTTPException):
    # 주소 자체가 없을 때(/posts/abc 등)도 JSON 대신 같은 안내 화면을 보여 준다.
    if exc.status_code == 404:
        return _not_found_page(request, "요청한 페이지를 찾을 수 없습니다.")
    return await http_exception_handler(request, exc)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000)

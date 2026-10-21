"""게시판 — /app/posts (보호). B6-2 의 CRUD·PRG 를 그대로 옮기고, 작성자 = 로그인한 회원.

없는 글(404)·남의 글(403)은 여기서 잡지 않는다 — main.py 전역 처리기가 같은 화면으로 바꾼다.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse

from auth.dependencies import CurrentMember, require_login
from auth.session import flash
from routers import see_other
from services.errors import FormError
from services.post_service import PostService, get_post_service
from templating import templates

router = APIRouter(prefix="/app/posts", tags=["posts"], dependencies=[Depends(require_login)])

Service = Annotated[PostService, Depends(get_post_service)]
# 기본값을 "" 로 둔다 — 칸이 아예 빠진 요청도 422 JSON 대신 우리 검증 문구로 안내한다.
Text = Annotated[str, Form()]


def _form_page(request: Request, *, mode: str, values: dict, errors: dict, post_id=None,
               status_code: int = 200):
    action = "/app/posts" if mode == "create" else f"/app/posts/{post_id}/edit"
    cancel = "/app/posts" if mode == "create" else f"/app/posts/{post_id}"
    return templates.TemplateResponse(
        request, "posts/form.html",
        {"mode": mode, "action": action, "cancel": cancel, "values": values, "errors": errors},
        status_code=status_code,
    )


@router.get("", response_class=HTMLResponse)
def list_posts(request: Request, service: Service, q: str = ""):
    return templates.TemplateResponse(
        request, "posts/list.html", {"posts": service.list_posts(q), "q": q.strip()}
    )


@router.get("/new", response_class=HTMLResponse)
def new_post_form(request: Request):
    return _form_page(request, mode="create", values={}, errors={})


@router.post("")
def create_post(request: Request, service: Service, member: CurrentMember,
                title: Text = "", content: Text = ""):
    try:
        post = service.create_post(member.id, title, content)
    except FormError as exc:
        return _form_page(request, mode="create", values=exc.values, errors=exc.errors,
                          status_code=422)
    flash(request, "새 글을 저장했습니다.")
    return see_other(f"/app/posts/{post.id}")


@router.get("/{post_id:int}", response_class=HTMLResponse)
def post_detail(request: Request, post_id: int, service: Service, member: CurrentMember):
    return templates.TemplateResponse(
        request, "posts/detail.html", {"post": service.get_post(post_id), "me": member}
    )


@router.get("/{post_id:int}/edit", response_class=HTMLResponse)
def edit_post_form(request: Request, post_id: int, service: Service, member: CurrentMember):
    post = service.get_own_post(member.id, post_id)
    return _form_page(request, mode="edit", post_id=post_id, errors={},
                      values=post.model_dump(include={"title", "content"}))


@router.post("/{post_id:int}/edit")
def update_post(request: Request, post_id: int, service: Service, member: CurrentMember,
                title: Text = "", content: Text = ""):
    try:
        service.update_post(member.id, post_id, title, content)
    except FormError as exc:
        return _form_page(request, mode="edit", post_id=post_id, values=exc.values,
                          errors=exc.errors, status_code=422)
    flash(request, "글을 수정했습니다.")
    return see_other(f"/app/posts/{post_id}")


@router.post("/{post_id:int}/delete")
def delete_post(request: Request, post_id: int, service: Service, member: CurrentMember):
    service.delete_post(member.id, post_id)
    flash(request, "글을 삭제했습니다.")
    return see_other("/app/posts")

"""게시글 화면 — 목록·상세·작성·수정·삭제.

규칙 두 가지:
1. 화면을 "보여 주는" 요청은 GET, 데이터를 "바꾸는" 요청은 POST(HTML 폼)다.
2. POST 가 성공하면 화면을 바로 그리지 않고 303 으로 다른 GET 화면에 보낸다(PRG).
   그래서 새로고침(F5)은 마지막 GET 만 다시 부르고, 같은 글이 두 번 저장되지 않는다.

없는 글(PostNotFoundError)은 여기서 잡지 않는다 — main.py 의 예외 처리기가 한 곳에서
'찾을 수 없습니다' 화면으로 바꾼다. 라우터는 요청/응답과 화면 전환만 맡는다.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from services.post_service import PostService, PostValidationError, get_post_service
from templating import templates

router = APIRouter(prefix="/posts", tags=["posts"])

Service = Annotated[PostService, Depends(get_post_service)]
# 아래 핸들러에서 기본값을 "" 로 둔다 — 칸이 아예 빠진 요청도 422 JSON 대신 우리 검증 문구로 안내한다.
TitleForm = Annotated[str, Form()]
AuthorForm = Annotated[str, Form()]
ContentForm = Annotated[str, Form()]

# 리다이렉트 뒤 한 번 보여 줄 안내. 사용자 입력을 그대로 찍지 않도록 정해진 키만 받는다.
NOTICES = {
    "created": "새 글을 저장했습니다.",
    "updated": "글을 수정했습니다.",
    "deleted": "글을 삭제했습니다.",
}


def _see_other(url: str) -> RedirectResponse:
    """POST 다음에는 항상 303 See Other — 브라우저가 다음 요청을 GET 으로 바꿔 보낸다."""
    return RedirectResponse(url, status_code=303)


def _form_page(request: Request, *, mode: str, values: dict, errors: dict, post_id=None,
               status_code: int = 200):
    action = "/posts" if mode == "create" else f"/posts/{post_id}/edit"
    cancel = "/posts" if mode == "create" else f"/posts/{post_id}"
    return templates.TemplateResponse(
        request,
        "posts/form.html",
        {"mode": mode, "action": action, "cancel": cancel, "values": values,
         "errors": errors},
        status_code=status_code,
    )


# --- 목록·검색 ------------------------------------------------------------
@router.get("", response_class=HTMLResponse)
def list_posts(request: Request, service: Service, q: str = "", done: str = ""):
    return templates.TemplateResponse(
        request,
        "posts/list.html",
        {"posts": service.list_posts(q), "q": q.strip(), "notice": NOTICES.get(done)},
    )


# --- 작성 ---------------------------------------------------------------
@router.get("/new", response_class=HTMLResponse)
def new_post_form(request: Request):
    return _form_page(request, mode="create", values={}, errors={})


@router.post("")
def create_post(
    request: Request,
    service: Service,
    title: TitleForm = "",
    author: AuthorForm = "",
    content: ContentForm = "",
):
    try:
        post = service.create_post(title, author, content)
    except PostValidationError as exc:
        # 실패는 리다이렉트하지 않고 폼을 다시 그린다 — 친 내용이 지워지지 않게.
        return _form_page(request, mode="create", values=exc.values, errors=exc.errors,
                          status_code=422)
    return _see_other(f"/posts/{post.id}?done=created")


# --- 상세 ---------------------------------------------------------------
@router.get("/{post_id:int}", response_class=HTMLResponse)
def post_detail(request: Request, post_id: int, service: Service, done: str = ""):
    return templates.TemplateResponse(
        request,
        "posts/detail.html",
        {"post": service.get_post(post_id), "notice": NOTICES.get(done)},
    )


# --- 수정 ---------------------------------------------------------------
@router.get("/{post_id:int}/edit", response_class=HTMLResponse)
def edit_post_form(request: Request, post_id: int, service: Service):
    post = service.get_post(post_id)
    return _form_page(request, mode="edit", post_id=post_id, errors={},
                      values=post.model_dump(include={"title", "author", "content"}))


@router.post("/{post_id:int}/edit")
def update_post(
    request: Request,
    post_id: int,
    service: Service,
    title: TitleForm = "",
    author: AuthorForm = "",
    content: ContentForm = "",
):
    try:
        service.update_post(post_id, title, author, content)
    except PostValidationError as exc:
        return _form_page(request, mode="edit", post_id=post_id, values=exc.values,
                          errors=exc.errors, status_code=422)
    return _see_other(f"/posts/{post_id}?done=updated")


# --- 삭제 ---------------------------------------------------------------
@router.post("/{post_id:int}/delete")
def delete_post(post_id: int, service: Service):
    # 삭제도 데이터를 바꾸므로 GET 링크가 아니라 POST 폼 버튼으로만 받는다.
    service.delete_post(post_id)
    return _see_other("/posts?done=deleted")

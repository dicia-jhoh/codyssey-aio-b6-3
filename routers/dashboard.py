"""내 책장(대시보드) — GET /app. 로그인 후 첫 화면: 환영 문구 + 내가 빌린 책 + 메뉴."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from auth.dependencies import CurrentMember, require_login
from services.loan_service import MAX_ACTIVE, LoanService, get_loan_service
from services.post_service import PostService, get_post_service
from templating import templates

router = APIRouter(prefix="/app", tags=["app"], dependencies=[Depends(require_login)])


@router.get("", response_class=HTMLResponse)
def dashboard(request: Request, member: CurrentMember,
              loans: Annotated[LoanService, Depends(get_loan_service)],
              posts: Annotated[PostService, Depends(get_post_service)]):
    return templates.TemplateResponse(
        request, "app/dashboard.html",
        {"member": member, "my_loans": loans.my_active_loans(member.id),
         "max_active": MAX_ACTIVE, "recent_posts": posts.recent_posts(limit=3)},
    )

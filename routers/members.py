"""회원 — /app/members (보호). 회원 상세에 관계 데이터(대여 기록·게시글)를 함께 보여 준다."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from auth.dependencies import CurrentMember, require_login
from routers import see_other
from services.member_service import MemberService, get_member_service
from templating import templates

router = APIRouter(prefix="/app", tags=["members"], dependencies=[Depends(require_login)])


@router.get("/me")
def my_page(member: CurrentMember):
    return see_other(f"/app/members/{member.id}")


@router.get("/members/{member_id:int}", response_class=HTMLResponse)
def member_detail(request: Request, member_id: int, member: CurrentMember,
                  service: Annotated[MemberService, Depends(get_member_service)]):
    return templates.TemplateResponse(
        request, "members/detail.html", {"detail": service.get_detail(member_id), "me": member}
    )

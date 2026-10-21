"""홈 화면 — GET /"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from services.post_service import PostService, get_post_service
from templating import templates

router = APIRouter(tags=["home"])


@router.get("/", response_class=HTMLResponse)
def home(request: Request, service: PostService = Depends(get_post_service)):
    return templates.TemplateResponse(
        request, "home.html", {"recent": service.recent_posts(limit=3)}
    )

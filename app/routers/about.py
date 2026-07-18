from fastapi import APIRouter, Request

from app.templates import templates

router = APIRouter(prefix="/about")


@router.get("")
async def about(request: Request):
    return templates.TemplateResponse(request, "about.html", {})

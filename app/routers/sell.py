from fastapi import APIRouter, Request
from app.templates import templates

router = APIRouter()

@router.get("/sell")
async def sell_page(request: Request):
    return templates.TemplateResponse(request, "sell.html", {})

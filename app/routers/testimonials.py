from fastapi import APIRouter, Request

from app.templates import templates
from app.data.mock_testimonials import TESTIMONIALS

router = APIRouter(prefix="/testimonials")


@router.get("")
async def testimonials(request: Request):
    return templates.TemplateResponse(
        request, "testimonials.html", {"testimonials": TESTIMONIALS}
    )

from fastapi import APIRouter, Request

from app.templates import templates

router = APIRouter()


REGIONS = [
    {"name": "Peninsula", "slug": "peninsula"},
    {"name": "Silicon Valley", "slug": "silicon-valley"},
    {"name": "East Bay", "slug": "east-bay"},
    {"name": "Tri-Valley", "slug": "tri-valley"},
]

JOURNEYS = [
    {
        "title": "Buy",
        "description": "Prepare, compare, and move forward with a clear strategy.",
        "href": "/buy",
    },
    {
        "title": "Sell",
        "description": "Position your property thoughtfully from preparation through negotiation.",
        "href": "/sell",
    },
    {
        "title": "Relocate",
        "description": "Understand communities, priorities, and timing before making your move.",
        "href": "/buy#relocation",
    },
    {
        "title": "Invest",
        "description": "Evaluate opportunities through local context and disciplined decision support.",
        "href": "/buy#investing",
    },
]


@router.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"regions": REGIONS, "journeys": JOURNEYS},
    )

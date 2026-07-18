from fastapi import APIRouter, Request

from app.templates import templates
from app.data.mock_properties import get_all_areas

router = APIRouter()


# No verified market-data source is connected yet (see AGENTS.md: "Never invent
# market statistics... Use verified data only"). Every figure below is an
# explicit pending placeholder, never a generated or estimated number. Replace
# each `value: None` with real, sourced data as it becomes available.

MARKET_AT_A_GLANCE = [
    {"label": "Median Home Price", "value": None},
    {"label": "Price Change (YoY)", "value": None},
    {"label": "Median Days on Market", "value": None},
    {"label": "Homes Sold (Last Month)", "value": None},
    {"label": "Active Listings", "value": None},
    {"label": "Sale-to-List Ratio", "value": None},
]

LUXURY_MARKET = [
    {"label": "Median Price, $2M+ Homes", "value": None},
    {"label": "$2M+ Sales (Last Quarter)", "value": None},
    {"label": "Median Days on Market, $2M+", "value": None},
    {"label": "Cash Buyer Share", "value": None},
]

REGIONS = get_all_areas()


@router.get("/intelligence-center")
async def intelligence_center(request: Request):
    return templates.TemplateResponse(
        request,
        "intelligence_center.html",
        {
            "glance_stats": MARKET_AT_A_GLANCE,
            "luxury_stats": LUXURY_MARKET,
            "regions": REGIONS,
        },
    )

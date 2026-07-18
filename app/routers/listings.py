from fastapi import APIRouter, Request, Query

from app.templates import templates
from app.data.mock_properties import PROPERTIES, get_property_by_id, get_all_areas
from app.services.spam import render_timestamp

router = APIRouter(prefix="/listings")


@router.get("")
async def listings(
    request: Request,
    area: str = Query(default="all"),
    min_price: int = Query(default=0),
    max_price: int = Query(default=10000000),
    beds: int = Query(default=0),
):
    props = PROPERTIES
    if area != "all":
        props = [p for p in props if p["area"].lower() == area.lower()]
    if min_price > 0:
        props = [p for p in props if p["price"] >= min_price]
    if max_price < 10000000:
        props = [p for p in props if p["price"] <= max_price]
    if beds > 0:
        props = [p for p in props if p["beds"] >= beds]

    return templates.TemplateResponse(
        request,
        "listings.html",
        {
            "properties": props,
            "areas": get_all_areas(),
            "selected_area": area,
            "total": len(props),
        },
    )


@router.get("/{property_id}")
async def listing_detail(request: Request, property_id: int):
    prop = get_property_by_id(property_id)
    related = (
        [p for p in PROPERTIES if p["area"] == prop["area"] and p["id"] != property_id][:3]
        if prop
        else []
    )
    return templates.TemplateResponse(
        request,
        "listing_detail.html",
        {"property": prop, "related": related, "form_ts": render_timestamp()},
    )

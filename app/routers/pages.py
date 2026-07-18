from fastapi import APIRouter, Request

from app.templates import templates

router = APIRouter()


PAGES = {
    "/buy": {
        "title": "Buy",
        "heading": "Buy with Clarity and Confidence",
        "description": "A guided path for Bay Area buyers, from preparation through closing.",
    },
    "/financing": {
        "title": "Financing",
        "heading": "Financing Made Simple. Decisions Made Confidently.",
        "description": "A secure connection to approved financing resources through RE Mortgage.",
    },
}


@router.get("/buy")
@router.get("/financing")
async def approved_page_placeholder(request: Request):
    page = PAGES[request.url.path]
    return templates.TemplateResponse(request, "page_placeholder.html", {"page": page})


@router.get("/tools-resources")
async def tools_resources(request: Request):
    return templates.TemplateResponse(request, "tools_resources.html", {})


@router.get("/privacy-policy")
async def privacy_policy(request: Request):
    return templates.TemplateResponse(request, "privacy_policy.html", {})

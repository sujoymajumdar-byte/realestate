from fastapi import APIRouter, Request, Form
from pydantic import ValidationError

from app.templates import templates
from app.logging_config import get_leads_logger
from app.services.followupboss import send_lead_to_fub
from app.services.rate_limit import lead_form_limiter, client_ip
from app.services.spam import is_spam, render_timestamp
from app.services.validation import ValuationLeadForm, pydantic_errors_to_dict

router = APIRouter()
logger = get_leads_logger()


@router.get("/home-valuation")
async def home_valuation_page(request: Request):
    return templates.TemplateResponse(
        request, "home_valuation.html", {"submitted": False, "form_ts": render_timestamp()}
    )


@router.post("/home-valuation")
async def home_valuation_submit(
    request: Request,
    address: str = Form(""),
    bedrooms: str = Form(""),
    bathrooms: str = Form(""),
    property_type: str = Form(""),
    sqft: str = Form(""),
    name: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    notes: str = Form(""),
    hp_website: str = Form(""),
    form_ts: str = Form(""),
):
    ip = client_ip(request)
    form_data = {
        "address": address, "bedrooms": bedrooms, "bathrooms": bathrooms,
        "property_type": property_type, "sqft": sqft, "name": name,
        "phone": phone, "email": email, "notes": notes,
    }

    if not lead_form_limiter.allow(ip):
        logger.warning("lead_rate_limited form=valuation ip=%s", ip)
        return templates.TemplateResponse(
            request,
            "home_valuation.html",
            {"submitted": False, "rate_limited": True, "form_data": form_data, "form_ts": render_timestamp()},
            status_code=429,
        )

    if is_spam(hp_website, form_ts):
        logger.info("lead_spam_blocked form=valuation ip=%s", ip)
        return templates.TemplateResponse(request, "home_valuation.html", {"submitted": True})

    try:
        lead = ValuationLeadForm(
            address=address, bedrooms=bedrooms, bathrooms=bathrooms,
            property_type=property_type, sqft=sqft, name=name,
            phone=phone, email=email, notes=notes,
        )
    except ValidationError as exc:
        errors = pydantic_errors_to_dict(exc)
        logger.info("lead_validation_failed form=valuation ip=%s fields=%s", ip, list(errors))
        return templates.TemplateResponse(
            request,
            "home_valuation.html",
            {"submitted": False, "errors": errors, "form_data": form_data, "form_ts": render_timestamp()},
            status_code=422,
        )

    logger.info("lead_received form=valuation ip=%s email=%s", ip, lead.email)

    try:
        details = f"Address: {lead.address}. {lead.bedrooms} bed / {lead.bathrooms} bath, {lead.sqft} sqft, {lead.property_type}. Notes: {lead.notes}"
        delivered = send_lead_to_fub(
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            message=details,
            event_type="Property Inquiry",
        )
        logger.info("lead_fub_result form=valuation email=%s delivered=%s", lead.email, delivered)
    except Exception:
        logger.exception("lead_unexpected_error form=valuation email=%s", lead.email)

    return templates.TemplateResponse(request, "home_valuation.html", {"submitted": True})

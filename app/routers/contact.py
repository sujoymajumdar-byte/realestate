from fastapi import APIRouter, Request, Form
from pydantic import ValidationError

from app.templates import templates
from app.logging_config import get_leads_logger
from app.services.followupboss import send_lead_to_fub
from app.services.rate_limit import lead_form_limiter, client_ip
from app.services.spam import is_spam, render_timestamp
from app.services.validation import ContactLeadForm, pydantic_errors_to_dict

router = APIRouter(prefix="/contact")
logger = get_leads_logger()


@router.get("")
async def contact(request: Request):
    return templates.TemplateResponse(request, "contact.html", {"form_ts": render_timestamp()})


@router.post("")
async def contact_submit(
    request: Request,
    name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    interest: str = Form("general"),
    message: str = Form(""),
    hp_website: str = Form(""),
    form_ts: str = Form(""),
):
    ip = client_ip(request)
    form_data = {"name": name, "email": email, "phone": phone, "interest": interest, "message": message}

    if not lead_form_limiter.allow(ip):
        logger.warning("lead_rate_limited form=contact ip=%s", ip)
        return templates.TemplateResponse(
            request,
            "contact.html",
            {"rate_limited": True, "form_data": form_data, "form_ts": render_timestamp()},
            status_code=429,
        )

    if is_spam(hp_website, form_ts):
        logger.info("lead_spam_blocked form=contact ip=%s", ip)
        # Pretend success so the (likely automated) sender gets no signal
        # that it was detected. See docs/LEAD_FORMS_FLOW.md.
        return templates.TemplateResponse(
            request, "contact.html", {"success": True, "submitted_name": name or "there"},
        )

    try:
        lead = ContactLeadForm(name=name, email=email, phone=phone, interest=interest, message=message)
    except ValidationError as exc:
        errors = pydantic_errors_to_dict(exc)
        logger.info("lead_validation_failed form=contact ip=%s fields=%s", ip, list(errors))
        return templates.TemplateResponse(
            request,
            "contact.html",
            {"errors": errors, "form_data": form_data, "form_ts": render_timestamp()},
            status_code=422,
        )

    logger.info("lead_received form=contact ip=%s email=%s interest=%s", ip, lead.email, lead.interest)

    try:
        event_type = "Property Inquiry" if lead.interest and "property-" in message.lower() else "General Inquiry"
        delivered = send_lead_to_fub(
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            message=lead.message,
            event_type=event_type,
        )
        logger.info("lead_fub_result form=contact email=%s delivered=%s", lead.email, delivered)
    except Exception:
        # Belt-and-suspenders: send_lead_to_fub already catches its own
        # errors, but a lead must never be lost to an unexpected exception
        # in this handler either.
        logger.exception("lead_unexpected_error form=contact email=%s", lead.email)

    return templates.TemplateResponse(
        request,
        "contact.html",
        {"success": True, "submitted_name": lead.name},
    )

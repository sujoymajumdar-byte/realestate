from fastapi import APIRouter, Request, Form
from pydantic import ValidationError

from app.templates import templates
from app.logging_config import get_leads_logger
from app.services.followupboss import send_lead_to_fub
from app.services.rate_limit import lead_form_limiter, client_ip
from app.services.spam import is_spam, render_timestamp
from app.services.validation import NewsletterLeadForm, pydantic_errors_to_dict
from app.routers.blog import POSTS

router = APIRouter()
logger = get_leads_logger()


@router.post("/newsletter")
async def newsletter_signup(
    request: Request,
    email: str = Form(""),
    hp_website: str = Form(""),
    form_ts: str = Form(""),
):
    ip = client_ip(request)
    context = {"posts": POSTS, "form_ts": render_timestamp()}

    if not lead_form_limiter.allow(ip):
        logger.warning("lead_rate_limited form=newsletter ip=%s", ip)
        return templates.TemplateResponse(
            request, "blog.html", {**context, "newsletter_rate_limited": True}, status_code=429,
        )

    if is_spam(hp_website, form_ts):
        logger.info("lead_spam_blocked form=newsletter ip=%s", ip)
        return templates.TemplateResponse(request, "blog.html", {**context, "newsletter_success": True})

    try:
        lead = NewsletterLeadForm(email=email)
    except ValidationError:
        logger.info("lead_validation_failed form=newsletter ip=%s", ip)
        return templates.TemplateResponse(
            request, "blog.html", {**context, "newsletter_error": True}, status_code=422,
        )

    logger.info("lead_received form=newsletter ip=%s email=%s", ip, lead.email)

    try:
        delivered = send_lead_to_fub(
            name=lead.email.split("@")[0],
            email=lead.email,
            message="Subscribed to the Homes by Madhu newsletter.",
            event_type="Registration",
            source="Homes by Madhu Website — Newsletter",
        )
        logger.info("lead_fub_result form=newsletter email=%s delivered=%s", lead.email, delivered)
    except Exception:
        logger.exception("lead_unexpected_error form=newsletter email=%s", lead.email)

    return templates.TemplateResponse(request, "blog.html", {**context, "newsletter_success": True})

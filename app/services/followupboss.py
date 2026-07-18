"""Pushes captured leads to Follow Up Boss as Events (FUB creates/updates the
Person automatically from the `person` block).

Uses the same Basic Auth + X-System / X-System-Key pattern already
established in app/register_fub.py. NOTE: the `type` values below (e.g.
"General Inquiry", "Property Inquiry") follow Follow Up Boss's commonly
documented Event types as of this writing — confirm the current allowed
values in the FUB API docs (or with your FUB account rep) before go-live,
since FUB rejects unrecognized event types with a 400.

This function never raises. A misconfigured or unreachable FUB is logged and
reported back as `False` so a CRM outage never breaks the user-facing form —
see docs/LEAD_FORMS_FLOW.md for the full error-handling rationale.
"""

import httpx

from app.config import FUB_API_KEY, FUB_SYSTEM, FUB_SYSTEM_KEY
from app.logging_config import get_leads_logger

FUB_EVENTS_ENDPOINT = "https://api.followupboss.com/v1/events"
REQUEST_TIMEOUT = 10.0

logger = get_leads_logger()


def send_lead_to_fub(
    *,
    name: str,
    email: str,
    phone: str = "",
    message: str = "",
    event_type: str = "General Inquiry",
    source: str = "Homes by Madhu Website",
) -> bool:
    if not (FUB_API_KEY and FUB_SYSTEM and FUB_SYSTEM_KEY):
        logger.warning("fub_skip reason=not_configured email=%s", email)
        return False

    parts = name.strip().split(" ", 1)
    first_name = parts[0] if parts else ""
    last_name = parts[1] if len(parts) > 1 else ""

    payload = {
        "source": source,
        "type": event_type,
        "message": message,
        "person": {
            "firstName": first_name,
            "lastName": last_name,
            "emails": [{"value": email}],
            "phones": [{"value": phone}] if phone else [],
        },
    }

    try:
        response = httpx.post(
            FUB_EVENTS_ENDPOINT,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "X-System": FUB_SYSTEM,
                "X-System-Key": FUB_SYSTEM_KEY,
            },
            json=payload,
            auth=(FUB_API_KEY, ""),
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        logger.info("fub_delivered email=%s type=%s status=%s", email, event_type, response.status_code)
        return True
    except httpx.HTTPStatusError as exc:
        logger.error(
            "fub_error email=%s type=%s status=%s body=%s",
            email, event_type, exc.response.status_code, exc.response.text[:500],
        )
        return False
    except httpx.HTTPError as exc:
        logger.error("fub_error email=%s type=%s error=%s", email, event_type, exc)
        return False

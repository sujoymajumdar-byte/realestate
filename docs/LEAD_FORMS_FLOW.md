# Lead Forms — Flow, Architecture, and Rationale

Every lead-capturing form on the site (Contact, Home Valuation, Listing Detail sidebar, Blog newsletter) shares one pipeline. This document is the reference for how it works and why each step exists.

## Forms covered

| Form | Route | Backend | FUB event type |
|---|---|---|---|
| Contact | `POST /contact` | `app/routers/contact.py` | `General Inquiry` (or `Property Inquiry` if the message references a property) |
| Listing Detail sidebar | `POST /contact` (same endpoint, pre-filled `interest=property-{id}`) | `app/routers/contact.py` | `Property Inquiry` |
| Home Valuation | `POST /home-valuation` | `app/routers/home_valuation.py` | `Property Inquiry` |
| Blog newsletter | `POST /newsletter` | `app/routers/newsletter.py` | `Registration` |

## Flow diagram

```mermaid
flowchart TD
    A[User submits form] --> B{Rate limit check<br/>app/services/rate_limit.py}
    B -- blocked --> B1[Render form again<br/>429 + friendly message<br/>"try again in a few minutes"]
    B -- allowed --> C{Spam check<br/>app/services/spam.py}
    C -- honeypot filled<br/>or submitted too fast --> C1[Log lead_spam_blocked<br/>Render SUCCESS state anyway<br/>skip validation + FUB, no signal given to sender]
    C -- clean --> D{Validate<br/>app/services/validation.py<br/>Pydantic model}
    D -- invalid --> D1[Log lead_validation_failed<br/>Render form again<br/>422 + field-level errors<br/>values preserved]
    D -- valid --> E[Log lead_received]
    E --> F[send_lead_to_fub<br/>app/services/followupboss.py]
    F -- FUB not configured<br/>or request fails --> F1[Log fub_error / fub_skip<br/>never raises]
    F -- delivered --> F2[Log fub_delivered]
    F1 --> G[Render SUCCESS state]
    F2 --> G[Render SUCCESS state]
```

## Why each step exists

**Rate limit before spam check, spam check before validation.** Rate limiting is the cheapest check (an in-memory dict lookup) and should reject abusive traffic before spending any more work on it. Spam detection runs next so a bot's field values never reach — and never fail — real validation (which would otherwise leak information about what the validator expects). Validation only runs against submissions that already look human.

**Spam is handled silently, not with an error.** A honeypot or time-trap hit renders the same success state a real user would see. Telling an automated sender "you were caught" only teaches it to adapt; a silent no-op is the standard practice. The lead is logged as blocked and never forwarded to Follow Up Boss or the user is never told anything failed.

**FUB delivery never raises, and its failure never blocks the success state.** `send_lead_to_fub()` (and the route handlers that call it) catch every exception. Rationale: a CRM outage is Madhu's problem to fix from the server logs, not the visitor's problem to see as a broken form. The tradeoff is explicit — see "Known limitation" below.

**Validation errors re-render the same page with the user's other answers preserved** (`form_data` passed back into the template) rather than redirecting to a generic error page, so a typo in the email field does not force re-entering the whole form.

**Every outcome is logged** (`app/logging_config.py`) with a consistent `key=value` message shape — `lead_received`, `lead_validation_failed`, `lead_spam_blocked`, `lead_rate_limited`, `fub_delivered`, `fub_error`, `fub_skip` — so a support engineer can `grep`/CloudWatch Insights-query for any specific outcome. Logging is deliberately minimal on PII: full name and email are logged (needed to manually chase a lead that failed FUB delivery), phone number and message body are not.

## Known limitation (flagged, not silently hidden)

If Follow Up Boss delivery fails, the visitor still sees "Message received" — the failure is only visible in server logs (`fub_error`). This was a deliberate choice (see above) but it means **a failed delivery is invisible unless someone is watching the logs.** Before this goes live, wire log-level alerting (e.g., a CloudWatch alarm on `fub_error` frequency) so a sustained FUB outage doesn't silently swallow real leads for days.

## Spam and rate-limit specifics

- **Honeypot** (`hp_field` CSS class in `base.css`): a field visually and programmatically hidden (`aria-hidden`, `tabindex="-1"`, off-screen positioning rather than `display:none`, which some bots detect and skip). Any non-empty value marks the submission as spam.
- **Time-trap**: a hidden `form_ts` field records the server-render timestamp; a submission arriving less than 1.5 seconds later is treated as automated (`app/services/spam.py`).
- **Rate limit**: 5 submissions per 10 minutes per client IP, shared across all lead forms (`app/services/rate_limit.py`). In-memory and per-process by design — see the module docstring for the scaling caveat if this app is ever run as more than one process.

## What still requires real credentials / follow-up

- `FUB_API_KEY`, `FUB_SYSTEM`, `FUB_SYSTEM_KEY` are unset in this environment (verified via `.env`), so `send_lead_to_fub()` currently logs `fub_skip reason=not_configured` and returns `False` for every submission. The pipeline is complete and tested against a mocked FUB call; it has not been tested against the real Follow Up Boss API.
- The FUB Event `type` values used (`General Inquiry`, `Property Inquiry`, `Registration`) follow FUB's commonly documented event types — confirm against the current FUB API docs or your account rep before go-live (see comment in `app/services/followupboss.py`).
- `docs/PRODUCTION_READINESS_REPORT.md` and `docs/DESIGN_SYSTEM.md` §21 cover the privacy-policy and consent-language legal review this feature still needs (`templates/privacy_policy.html` is a first draft, explicitly marked as such).

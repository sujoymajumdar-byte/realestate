"""Lightweight, dependency-free spam defenses for lead forms.

Two checks, combined:
1. Honeypot: a field hidden from sighted and assistive-tech users alike
   (see `.hp-field` in base.css) that only an automated form-filler would
   populate.
2. Time-trap: a hidden render timestamp; a submission arriving faster than a
   human could plausibly read and fill the form is treated as automated.

A hit on either check is treated as spam and handled the same way by the
caller: pretend success, skip validation/FUB delivery, log it.
"""

import time

MIN_HUMAN_SUBMIT_SECONDS = 1.5


def is_spam(honeypot_value: str, rendered_at: str) -> bool:
    if honeypot_value.strip():
        return True
    try:
        rendered_ts = float(rendered_at)
    except (TypeError, ValueError):
        # Malformed/missing timestamp is itself suspicious (a real browser
        # always round-trips the hidden field untouched).
        return True
    return (time.time() - rendered_ts) < MIN_HUMAN_SUBMIT_SECONDS


def render_timestamp() -> str:
    return f"{time.time():.3f}"

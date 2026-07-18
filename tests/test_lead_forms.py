import time

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.rate_limit import lead_form_limiter

client = TestClient(app)


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    """Every request in this file shares one client identity (TestClient has
    no real per-test IP), so state must not leak between tests."""
    lead_form_limiter.reset()
    yield
    lead_form_limiter.reset()


def human_ts(seconds_ago: float = 5.0) -> str:
    """A render timestamp old enough to pass the spam time-trap."""
    return f"{time.time() - seconds_ago:.3f}"


def now_ts() -> str:
    """A render timestamp that looks like it was submitted instantly."""
    return f"{time.time():.3f}"


# ---------------------------------------------------------------------------
# Contact form
# ---------------------------------------------------------------------------

class TestContactForm:
    def test_valid_submission_succeeds_and_calls_fub(self, monkeypatch):
        calls = {}

        def fake_send(**kwargs):
            calls.update(kwargs)
            return True

        monkeypatch.setattr("app.routers.contact.send_lead_to_fub", fake_send)

        resp = client.post(
            "/contact",
            data={
                "name": "Jane Smith",
                "email": "jane@example.com",
                "phone": "(650) 555-0100",
                "interest": "buying",
                "message": "I would like to schedule a showing.",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )

        assert resp.status_code == 200
        assert "Thank you, Jane Smith" in resp.text
        assert calls["email"] == "jane@example.com"
        assert calls["name"] == "Jane Smith"

    def test_honeypot_filled_blocks_fub_but_shows_success(self, monkeypatch):
        called = {"hit": False}

        def fake_send(**kwargs):
            called["hit"] = True
            return True

        monkeypatch.setattr("app.routers.contact.send_lead_to_fub", fake_send)

        resp = client.post(
            "/contact",
            data={
                "name": "Bot",
                "email": "bot@example.com",
                "message": "spam spam spam",
                "hp_website": "http://spam.example",  # a human never fills this
                "form_ts": human_ts(),
            },
        )

        assert resp.status_code == 200
        assert "Thank you" in resp.text  # bot gets no signal it was caught
        assert called["hit"] is False  # but it never reached the CRM

    def test_submitted_too_fast_is_treated_as_spam(self, monkeypatch):
        called = {"hit": False}
        monkeypatch.setattr("app.routers.contact.send_lead_to_fub", lambda **k: called.update(hit=True) or True)

        resp = client.post(
            "/contact",
            data={
                "name": "Speed Bot",
                "email": "fast@example.com",
                "message": "instant submission",
                "hp_website": "",
                "form_ts": now_ts(),  # rendered "just now" — no human is this fast
            },
        )

        assert resp.status_code == 200
        assert called["hit"] is False

    def test_invalid_email_returns_422_with_field_error(self):
        resp = client.post(
            "/contact",
            data={
                "name": "Jane Smith",
                "email": "not-an-email",
                "message": "Hello there, I am interested.",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )
        assert resp.status_code == 422
        assert "email" in resp.text.lower()
        assert "Jane Smith" in resp.text  # other fields are preserved

    def test_missing_required_message_returns_422(self):
        resp = client.post(
            "/contact",
            data={
                "name": "Jane Smith",
                "email": "jane@example.com",
                "message": "",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )
        assert resp.status_code == 422

    def test_rate_limit_blocks_after_max_attempts(self, monkeypatch):
        monkeypatch.setattr("app.routers.contact.send_lead_to_fub", lambda **k: True)
        payload = {
            "name": "Jane Smith",
            "email": "jane@example.com",
            "message": "Repeated inquiry about a property.",
            "hp_website": "",
        }
        for _ in range(5):
            resp = client.post("/contact", data={**payload, "form_ts": human_ts()})
            assert resp.status_code == 200

        blocked = client.post("/contact", data={**payload, "form_ts": human_ts()})
        assert blocked.status_code == 429
        assert "too many" in blocked.text.lower()

    def test_fub_outage_does_not_break_the_form(self, monkeypatch):
        def fake_send(**kwargs):
            raise RuntimeError("FUB is down")

        monkeypatch.setattr("app.routers.contact.send_lead_to_fub", fake_send)

        resp = client.post(
            "/contact",
            data={
                "name": "Jane Smith",
                "email": "jane@example.com",
                "message": "Testing resilience to a CRM outage.",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )
        # The user must still see success even though the CRM call blew up.
        assert resp.status_code == 200
        assert "Thank you" in resp.text


# ---------------------------------------------------------------------------
# Home Valuation form
# ---------------------------------------------------------------------------

class TestHomeValuationForm:
    def test_valid_submission_succeeds_and_calls_fub(self, monkeypatch):
        calls = {}
        monkeypatch.setattr(
            "app.routers.home_valuation.send_lead_to_fub",
            lambda **kwargs: calls.update(kwargs) or True,
        )

        resp = client.post(
            "/home-valuation",
            data={
                "address": "123 Main St, Burlingame, CA",
                "bedrooms": "4",
                "bathrooms": "3",
                "property_type": "Single Family",
                "sqft": "2400",
                "name": "Jane Smith",
                "phone": "",
                "email": "jane@example.com",
                "notes": "",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )

        assert resp.status_code == 200
        assert "Thank you" in resp.text
        assert calls["email"] == "jane@example.com"

    def test_missing_address_returns_422(self):
        resp = client.post(
            "/home-valuation",
            data={
                "address": "",
                "name": "Jane Smith",
                "email": "jane@example.com",
                "hp_website": "",
                "form_ts": human_ts(),
            },
        )
        assert resp.status_code == 422

    def test_honeypot_blocks_fub(self, monkeypatch):
        called = {"hit": False}
        monkeypatch.setattr(
            "app.routers.home_valuation.send_lead_to_fub",
            lambda **k: called.update(hit=True) or True,
        )
        resp = client.post(
            "/home-valuation",
            data={
                "address": "123 Main St, Burlingame, CA",
                "name": "Bot",
                "email": "bot@example.com",
                "hp_website": "filled-by-a-bot",
                "form_ts": human_ts(),
            },
        )
        assert resp.status_code == 200
        assert called["hit"] is False


# ---------------------------------------------------------------------------
# Newsletter form
# ---------------------------------------------------------------------------

class TestNewsletterForm:
    def test_valid_email_succeeds_and_calls_fub(self, monkeypatch):
        calls = {}
        monkeypatch.setattr(
            "app.routers.newsletter.send_lead_to_fub",
            lambda **kwargs: calls.update(kwargs) or True,
        )
        resp = client.post(
            "/newsletter",
            data={"email": "reader@example.com", "hp_website": "", "form_ts": human_ts()},
        )
        assert resp.status_code == 200
        assert "subscribing" in resp.text.lower()
        assert calls["email"] == "reader@example.com"

    def test_invalid_email_returns_422(self):
        resp = client.post(
            "/newsletter",
            data={"email": "not-an-email", "hp_website": "", "form_ts": human_ts()},
        )
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# Supporting pages / services
# ---------------------------------------------------------------------------

def test_privacy_policy_page_loads():
    resp = client.get("/privacy-policy")
    assert resp.status_code == 200
    assert "Privacy Policy" in resp.text


def test_fub_service_returns_false_when_not_configured():
    """With no FUB_* env vars set (the default in this repo's .env), the
    service must skip gracefully rather than raise."""
    from app.services.followupboss import send_lead_to_fub

    result = send_lead_to_fub(name="Jane Smith", email="jane@example.com", message="hi")
    assert result is False

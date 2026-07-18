import json

import httpx

from app.config import FUB_API_KEY, FUB_SYSTEM, FUB_SYSTEM_KEY, FUB_WEBHOOK_URL

FUB_WEBHOOKS_ENDPOINT = "https://api.followupboss.com/v1/webhooks"


def register_webhook() -> None:
    missing = [
        name
        for name, value in {
            "FUB_API_KEY": FUB_API_KEY,
            "FUB_SYSTEM": FUB_SYSTEM,
            "FUB_SYSTEM_KEY": FUB_SYSTEM_KEY,
            "FUB_WEBHOOK_URL": FUB_WEBHOOK_URL,
        }.items()
        if not value
    ]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    response = httpx.post(
        FUB_WEBHOOKS_ENDPOINT,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-System": FUB_SYSTEM,
            "X-System-Key": FUB_SYSTEM_KEY,
        },
        json={
            "event": "callsCreated",
            "url": FUB_WEBHOOK_URL,
            "system": FUB_SYSTEM,
        },
        auth=(FUB_API_KEY, ""),
        timeout=15.0,
    )
    response.raise_for_status()
    print("Webhook registration succeeded.")
    print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    register_webhook()

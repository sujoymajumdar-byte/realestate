import json
import anthropic
from app.config import ANTHROPIC_API_KEY

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def get_market_trends(area: str = "San Jose, CA") -> dict:
    """Generate Bay Area real estate market trends using Claude Haiku."""
    if not ANTHROPIC_API_KEY:
        return _fallback_data(area)
    client = _get_client()

    prompt = f"""You are a Bay Area real estate market analyst. Generate realistic current market trend data for {area}.

Return ONLY a JSON object with this exact structure (no markdown, no explanation):
{{
  "area": "{area}",
  "median_home_price": "$1.4M",
  "price_change_yoy": "+8.2%",
  "median_days_on_market": 12,
  "homes_sold_last_month": 284,
  "active_listings": 1847,
  "sale_to_list_ratio": "103%",
  "price_trend": "rising",
  "market_summary": "A concise 2-sentence market summary for buyers and sellers.",
  "chart_labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
  "chart_prices": [1320000, 1355000, 1380000, 1390000, 1415000, 1430000],
  "hot_neighborhoods": [
    {{"name": "Willow Glen", "change": "+11%"}},
    {{"name": "Almaden Valley", "change": "+9%"}},
    {{"name": "Evergreen", "change": "+7%"}}
  ]
}}

Use realistic Bay Area data. Prices should reflect the current high-cost market."""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except Exception:
        return _fallback_data(area)


def _fallback_data(area: str) -> dict:
    return {
        "area": area,
        "median_home_price": "$1.4M",
        "price_change_yoy": "+8.2%",
        "median_days_on_market": 12,
        "homes_sold_last_month": 284,
        "active_listings": 1847,
        "sale_to_list_ratio": "103%",
        "price_trend": "rising",
        "market_summary": "The Bay Area real estate market remains competitive with strong demand and limited inventory. Buyers should be prepared to move quickly and work with an experienced agent to succeed.",
        "chart_labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "chart_prices": [1320000, 1355000, 1380000, 1390000, 1415000, 1430000],
        "hot_neighborhoods": [
            {"name": "Willow Glen", "change": "+11%"},
            {"name": "Almaden Valley", "change": "+9%"},
            {"name": "Evergreen", "change": "+7%"},
        ],
    }

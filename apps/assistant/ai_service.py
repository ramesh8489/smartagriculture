"""
AI Farmer Assistant — farmer types a question, gets AI-generated agricultural guidance.

Calls the Anthropic Claude API if AI_ASSISTANT_API_KEY is set in settings.
Falls back to a small rule-based responder so the feature is demoable
without any API key (handy for an offline college demo/viva).

To go live: pip install anthropic, then set AI_ASSISTANT_API_KEY.
"""

from django.conf import settings

SYSTEM_PROMPT = (
    "You are an agriculture assistant for Indian farmers using a farm "
    "management app. Give short, practical, actionable advice about crops, "
    "soil, irrigation, pests, and market decisions. Keep answers under 150 words."
)

_FALLBACK_RULES = [
    (["pest", "insect", "bug"], "Inspect the underside of leaves for eggs. For most common pests, a neem-oil spray (5ml/litre) applied in the evening works well and is low-cost. If the infestation is heavy, consult your local Krishi Vigyan Kendra for a targeted pesticide recommendation."),
    (["water", "irrigat"], "As a general rule, most row crops need 25-35mm of water per week. Drip irrigation cuts water use by 30-50% versus flood irrigation and reduces fungal disease risk. Check the Irrigation module for a schedule based on your crop and soil type."),
    (["price", "sell", "market"], "Check the Market module's price comparison page before selling — prices for the same crop can vary 10-20% between nearby mandis. Selling in smaller batches across 2-3 weeks, rather than all at once, often gets a better average price."),
    (["disease", "yellow", "spot", "fungus"], "Yellowing or spotting often points to a nutrient deficiency or early fungal infection. Use the AI Disease Detection module to upload a photo of the affected leaf for a specific diagnosis and treatment plan."),
    (["fertilizer", "nutrient", "npk"], "A balanced NPK ratio depends on your soil test and crop stage — vegetative growth favours more nitrogen, flowering/fruiting favours phosphorus and potassium. Get a soil test done if you haven't in the last 2 years; it usually pays for itself."),
]


def ask_assistant(question, conversation_history=None):
    """Returns a plain-text answer string."""
    api_key = settings.AI_ASSISTANT_API_KEY

    if api_key and not api_key.startswith("PUT-YOUR"):
        return _ask_live_model(question, conversation_history, api_key)
    return _ask_fallback(question)


def _ask_fallback(question):
    q_lower = question.lower()
    for keywords, answer in _FALLBACK_RULES:
        if any(k in q_lower for k in keywords):
            return answer
    return (
        "Thanks for your question! (Demo mode — connect AI_ASSISTANT_API_KEY "
        "in settings.py for full AI-generated answers.) In general: check soil "
        "moisture before irrigating, rotate crops each season to protect soil "
        "health, and use the app's Disease Detection and Market modules for "
        "specific, data-backed decisions."
    )


def _ask_live_model(question, conversation_history, api_key):
    import requests

    messages = []
    for msg in (conversation_history or []):
        messages.append({"role": msg["role"] if msg["role"] == "user" else "assistant", "content": msg["content"]})
    messages.append({"role": "user", "content": question})

    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-6",
            "max_tokens": 400,
            "system": SYSTEM_PROMPT,
            "messages": messages,
        },
        timeout=20,
    )
    response.raise_for_status()
    data = response.json()
    text_blocks = [b["text"] for b in data.get("content", []) if b.get("type") == "text"]
    return "\n".join(text_blocks) or _ask_fallback(question)

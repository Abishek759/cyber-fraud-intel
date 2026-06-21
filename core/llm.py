import os

try:
    import anthropic as _anthropic
    _client = _anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", ""))
    LLM_AVAILABLE = bool(os.environ.get("ANTHROPIC_API_KEY"))
except Exception:
    _client = None
    LLM_AVAILABLE = False


def call_llm(prompt, system="", max_tokens=512):
    if not LLM_AVAILABLE or _client is None:
        return None
    try:
        msg = _client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=max_tokens,
            system=system or "You are a Kerala Police cyber fraud investigation assistant. Be concise and direct.",
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text
    except Exception:
        return None

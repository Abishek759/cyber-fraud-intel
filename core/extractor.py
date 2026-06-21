import re
import json
from .llm import call_llm, LLM_AVAILABLE

_PATTERNS = {
    "phones":   r'\b[6-9]\d{9}\b',
    "upis":     r'\b[\w.\-]+@(?:okaxis|oksbi|okhdfcbank|okicici|paytm|ibl|ybl|apl|upi|rbl|sbi|axl|barodampay|okbizaxis|oksbibank)\b',
    "accounts": r'\b\d{9,18}\b',
    "ifsc":     r'\b[A-Z]{4}0[A-Z0-9]{6}\b',
    "urls":     r'https?://[^\s]+|www\.[^\s]+',
    "wallets":  r'\b(?:0x[a-fA-F0-9]{40}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b',
}


def _regex_extract(text):
    result = {}
    for key, pat in _PATTERNS.items():
        result[key] = list(set(re.findall(pat, text)))
    return result


def extract(text):
    base = _regex_extract(text)

    if LLM_AVAILABLE:
        prompt = f"""Extract ALL fraud-related identifiers from this complaint (may contain Malayalam or English).
Return ONLY valid JSON, no explanation.

Complaint:
{text}

JSON format:
{{"phones":[],"upis":[],"accounts":[],"ifsc":[],"urls":[],"wallets":[],"fraud_type":"","amount_lost":0}}"""

        raw = call_llm(prompt, max_tokens=400)
        if raw:
            try:
                # Strip markdown fences if present
                raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
                raw = re.sub(r"\n?```$", "", raw.strip())
                parsed = json.loads(raw)
                for key in ["phones", "upis", "accounts", "ifsc", "urls", "wallets"]:
                    combined = list(set(base.get(key, []) + parsed.get(key, [])))
                    base[key] = [v for v in combined if v]
                base["fraud_type"] = parsed.get("fraud_type", "")
                base["amount_lost"] = parsed.get("amount_lost", 0)
            except Exception:
                pass

    return base

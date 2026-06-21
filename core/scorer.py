from datetime import datetime, timezone


def _parse_ts(ts):
    if ts is None:
        return None
    if isinstance(ts, datetime):
        return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)
    except Exception:
        return None


def score_complaint(complaint, ring_info=None):
    score = 0
    details = {}

    filed_at = _parse_ts(complaint.get("timestamp"))
    if filed_at:
        now = datetime.now(tz=timezone.utc)
        hours = max(0.0, (now - filed_at).total_seconds() / 3600)
        details["hours_elapsed"] = round(hours, 2)

        if hours < 0.5:
            score += 50
            remaining_min = int((0.5 - hours) * 60)
            details["freeze_window"] = f"{remaining_min} min remaining"
            details["urgency_pct"] = 100
        elif hours < 1:
            score += 40
            remaining_min = int((1 - hours) * 60)
            details["freeze_window"] = f"{remaining_min} min remaining"
            details["urgency_pct"] = 80
        elif hours < 4:
            score += 30
            details["freeze_window"] = f"{round(4 - hours, 1)} hr window"
            details["urgency_pct"] = 60
        elif hours < 24:
            score += 20
            details["freeze_window"] = f"{int(24 - hours)} hr window"
            details["urgency_pct"] = 40
        else:
            score += 5
            details["freeze_window"] = f"Window closed ({hours:.0f} hr ago)"
            details["urgency_pct"] = 10
    else:
        details.update({"freeze_window": "Unknown", "urgency_pct": 50, "hours_elapsed": 0})

    amount = int(complaint.get("amount_lost") or 0)
    if amount > 100000:
        score += 20
    elif amount > 50000:
        score += 15
    elif amount > 10000:
        score += 10
    else:
        score += 5
    details["amount_lost"] = amount

    if ring_info:
        score += 20
        ring_size = ring_info.get("size", 1)
        if ring_size >= 3:
            score += 10
        details["ring_size"] = ring_size
        details["hub_account"] = ring_info.get("hub_account")
    else:
        details["ring_size"] = 1
        details["hub_account"] = None

    score = min(score, 100)
    if score >= 80:
        urgency = "CRITICAL"
    elif score >= 60:
        urgency = "HIGH"
    elif score >= 40:
        urgency = "MEDIUM"
    else:
        urgency = "LOW"

    return {"score": score, "urgency": urgency, "details": details}

from .extractor import extract, LLM_AVAILABLE
from .linker import FraudGraph
from .scorer import score_complaint
from .reporter import generate_briefing

_graph = FraudGraph()


def get_graph():
    return _graph


def investigate(complaint):
    cid = complaint["id"]
    text = complaint.get("complaint_text", "")

    log = []

    # Step 1: Extract
    mode = "LLM + regex" if LLM_AVAILABLE else "regex"
    identifiers = extract(text)
    all_ids = [
        v
        for k in ["phones", "upis", "accounts", "urls", "wallets"]
        for v in identifiers.get(k, [])
    ]
    log.append(f"✓ Extracted {len(all_ids)} identifier(s) via {mode}: {', '.join(all_ids[:4]) or 'none found'}")

    if not complaint.get("fraud_type") and identifiers.get("fraud_type"):
        complaint = dict(complaint)
        complaint["fraud_type"] = identifiers["fraud_type"]
    if not complaint.get("amount_lost") and identifiers.get("amount_lost"):
        complaint = dict(complaint)
        complaint["amount_lost"] = identifiers["amount_lost"]

    # Step 2: Link
    meta = {
        "victim_name": complaint.get("victim_name"),
        "district": complaint.get("district"),
        "amount_lost": complaint.get("amount_lost"),
    }
    _graph.add_complaint(cid, identifiers, meta=meta)
    ring_info = _graph.get_ring(cid)

    if ring_info:
        shared = [s["value"] for s in ring_info["shared_identifiers"][:2]]
        log.append(
            f"✓ RING DETECTED — linked to {ring_info['size'] - 1} complaint(s) "
            f"via: {', '.join(shared)}"
        )
    else:
        log.append("✓ No ring links — isolated case (will auto-link on future matches)")

    # Step 3: Score
    score_info = score_complaint(complaint, ring_info)
    log.append(
        f"✓ Urgency: {score_info['urgency']} ({score_info['score']}/100) — "
        f"Freeze window: {score_info['details'].get('freeze_window', '?')}"
    )

    # Step 4: Brief
    briefing = generate_briefing(complaint, identifiers, ring_info, score_info)
    brief_mode = "LLM narrative" if LLM_AVAILABLE else "template"
    log.append(f"✓ Officer briefing generated ({brief_mode} mode)")

    return {
        "complaint_id": cid,
        "identifiers": identifiers,
        "ring": ring_info,
        "score": score_info,
        "briefing": briefing,
        "complaint": complaint,
        "pipeline_log": log,
    }

from .llm import call_llm, LLM_AVAILABLE


def generate_briefing(complaint, identifiers, ring_info, score_info):
    victim = complaint.get("victim_name", "the victim")
    district = complaint.get("district", "Unknown")
    amount = int(complaint.get("amount_lost") or 0)
    fraud_type = complaint.get("fraud_type") or identifiers.get("fraud_type") or "cyber fraud"
    freeze_window = score_info["details"].get("freeze_window", "unknown")
    urgency = score_info["urgency"]

    upis = identifiers.get("upis", [])
    phones = identifiers.get("phones", [])
    accounts = identifiers.get("accounts", [])
    freeze_targets = upis + accounts + phones

    if LLM_AVAILABLE:
        ring_context = (
            f"RING DETECTED: {ring_info['size']} complaints share {', '.join(s['value'] for s in ring_info['shared_identifiers'][:2])}. Hub: {ring_info.get('hub_account')}"
            if ring_info else "Isolated case — no ring links found yet."
        )
        prompt = f"""You are a Kerala Police cyber fraud intelligence system. Write a concise 3-paragraph officer briefing.

COMPLAINT DETAILS:
Victim: {victim}, District: {district}
Amount Lost: ₹{amount:,}
Fraud Type: {fraud_type}
UPI IDs: {', '.join(upis) or 'None'}
Phones: {', '.join(phones) or 'None'}
Accounts: {', '.join(accounts) or 'None'}
Ring: {ring_context}
Urgency: {urgency} | Freeze Window: {freeze_window}

Write exactly 3 paragraphs:
1. What happened (2 sentences max)
2. Intelligence — ring links, organised crime indicators
3. Immediate action — exact account/UPI to freeze NOW, who to call

Be direct. Address officer as "Officer". No headers."""

        result = call_llm(prompt, max_tokens=450)
        if result:
            return result

    # Template fallback
    p1 = f"Officer, {victim} from {district} reported a {fraud_type} with a loss of ₹{amount:,}."

    if ring_info:
        shared_vals = [s["value"] for s in ring_info["shared_identifiers"][:2]]
        hub = ring_info.get("hub_account", "unknown")
        p2 = (
            f"RING DETECTED: This complaint links to {ring_info['size'] - 1} other complaint(s) "
            f"via shared identifier(s): {', '.join(shared_vals)}. "
            f"Hub account: {hub}. This is an organised fraud ring — prioritise accordingly."
        )
    else:
        p2 = "No ring links detected yet. File in the system; automatic re-linking will trigger if matching identifiers appear in future complaints."

    if freeze_targets:
        p3 = (
            f"IMMEDIATE ACTION: Contact nodal officer at the relevant bank. "
            f"Freeze: {freeze_targets[0]}. "
            f"File on NCRP portal (cybercrime.gov.in). "
            f"Freeze window: {freeze_window}. Every minute counts."
        )
    else:
        p3 = (
            f"No UPI/account identifiers extracted. Escalate to cyber cell for manual extraction. "
            f"Freeze window: {freeze_window}."
        )

    return f"{p1}\n\n{p2}\n\n{p3}"

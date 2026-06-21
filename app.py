import os
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

from core.agent import get_graph, investigate
from data.sample_complaints import get_sample_complaints

app = Flask(__name__)

_investigations: dict = {}
_complaints: dict = {}


def _load_samples():
    # Pass 1: build the full graph
    samples = get_sample_complaints()
    for c in samples:
        _complaints[c["id"]] = c
        _investigations[c["id"]] = investigate(c)

    # Pass 2: re-score with complete graph so ring detection is accurate for early complaints
    from core.agent import get_graph as _gg
    from core.scorer import score_complaint
    from core.reporter import generate_briefing

    g = _gg()
    for cid, c in _complaints.items():
        ring_info = g.get_ring(cid)
        score_info = score_complaint(c, ring_info)
        ids = _investigations[cid]["identifiers"]
        briefing = generate_briefing(c, ids, ring_info, score_info)
        log = list(_investigations[cid]["pipeline_log"])
        if ring_info:
            shared = [s["value"] for s in ring_info["shared_identifiers"][:2]]
            log[1] = f"✓ RING DETECTED — linked to {ring_info['size'] - 1} complaint(s) via: {', '.join(shared)}"
        log[2] = (
            f"✓ Urgency: {score_info['urgency']} ({score_info['score']}/100) — "
            f"Freeze window: {score_info['details'].get('freeze_window', '?')}"
        )
        _investigations[cid].update({"ring": ring_info, "score": score_info,
                                      "briefing": briefing, "pipeline_log": log})


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/complaints")
def api_complaints():
    rows = []
    for cid, inv in _investigations.items():
        c = inv["complaint"]
        ring = inv.get("ring")
        rows.append({
            "id": cid,
            "victim_name": c.get("victim_name", "Unknown"),
            "district": c.get("district", "Unknown"),
            "fraud_type": c.get("fraud_type", "Unknown"),
            "amount_lost": c.get("amount_lost", 0),
            "urgency": inv["score"]["urgency"],
            "score": inv["score"]["score"],
            "freeze_window": inv["score"]["details"].get("freeze_window", "?"),
            "ring_size": inv["score"]["details"].get("ring_size", 1),
            "hub_account": inv["score"]["details"].get("hub_account"),
            "timestamp": c.get("timestamp"),
            "hours_elapsed": inv["score"]["details"].get("hours_elapsed", 0),
        })
    rows.sort(key=lambda x: x["score"], reverse=True)
    return jsonify(rows)


@app.route("/api/graph")
def api_graph():
    g = get_graph()
    return jsonify(g.get_graph_data(investigations=_investigations))


@app.route("/api/investigate/<complaint_id>")
def api_get_investigation(complaint_id):
    inv = _investigations.get(complaint_id)
    if not inv:
        return jsonify({"error": "Not found"}), 404
    return jsonify(inv)


@app.route("/api/investigate", methods=["POST"])
def api_post_investigate():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    if "id" not in data:
        data["id"] = "CMP" + str(uuid.uuid4())[:5].upper()
    if "timestamp" not in data:
        data["timestamp"] = datetime.now(tz=timezone.utc).isoformat()

    _complaints[data["id"]] = data
    result = investigate(data)
    _investigations[data["id"]] = result
    return jsonify(result)


# Load samples at import time so gunicorn workers pick it up
_load_samples()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)

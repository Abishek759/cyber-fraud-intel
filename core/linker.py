import networkx as nx
from collections import defaultdict

_LINKABLE = {"phones", "upis", "accounts"}


class FraudGraph:
    def __init__(self):
        self.G = nx.Graph()
        self._complaint_meta = {}

    def add_complaint(self, complaint_id, identifiers, meta=None):
        self.G.add_node(complaint_id, node_type="complaint")
        self._complaint_meta[complaint_id] = meta or {}

        for id_type in _LINKABLE:
            for val in identifiers.get(id_type, []):
                if not val or not val.strip():
                    continue
                node_id = f"{id_type}:{val}"
                if not self.G.has_node(node_id):
                    self.G.add_node(node_id, node_type=id_type, value=val)
                self.G.add_edge(complaint_id, node_id)

    def get_ring(self, complaint_id):
        if complaint_id not in self.G:
            return None

        component = nx.node_connected_component(self.G, complaint_id)
        id_nodes = [n for n in component if ":" in n]
        complaint_nodes = [n for n in component if ":" not in n]

        shared = []
        hub = None
        max_conn = 0

        for id_node in id_nodes:
            linked = [n for n in self.G.neighbors(id_node) if ":" not in n]
            if len(linked) >= 2:
                id_type, val = id_node.split(":", 1)
                shared.append({"type": id_type, "value": val, "complaint_count": len(linked)})
                if len(linked) > max_conn:
                    max_conn = len(linked)
                    hub = val

        if not shared:
            return None

        return {
            "size": len(complaint_nodes),
            "complaint_ids": complaint_nodes,
            "shared_identifiers": shared,
            "hub_account": hub,
        }

    def get_graph_data(self, investigations=None):
        nodes, edges = [], []
        investigations = investigations or {}

        urgency_bg = {
            "CRITICAL": "#7f1d1d",
            "HIGH": "#7c2d12",
            "MEDIUM": "#713f12",
            "LOW": "#14532d",
        }
        urgency_border = {
            "CRITICAL": "#ef4444",
            "HIGH": "#f97316",
            "MEDIUM": "#eab308",
            "LOW": "#22c55e",
        }

        for node, data in self.G.nodes(data=True):
            ntype = data.get("node_type", "unknown")
            if ":" not in node:
                inv = investigations.get(node, {})
                urgency = inv.get("score", {}).get("urgency", "LOW")
                c = inv.get("complaint", {})
                title = (
                    f"{node} | {c.get('victim_name','?')} | "
                    f"₹{c.get('amount_lost',0):,} | {urgency}"
                )
                color = {
                    "background": urgency_bg.get(urgency, "#1e3a5f"),
                    "border": urgency_border.get(urgency, "#3b82f6"),
                    "highlight": {"background": urgency_border.get(urgency, "#3b82f6"), "border": "#ffffff"},
                }
                nodes.append({
                    "id": node, "label": node, "group": "complaint",
                    "title": title, "color": color, "size": 28,
                })
            else:
                id_type, val = node.split(":", 1)
                linked_complaints = [n for n in self.G.neighbors(node) if ":" not in n]
                title = f"{id_type.upper()}: {val}\nShared by {len(linked_complaints)} complaint(s)"
                nodes.append({
                    "id": node,
                    "label": val[:18] + ("…" if len(val) > 18 else ""),
                    "group": id_type,
                    "title": title,
                })

        for u, v in self.G.edges():
            edges.append({"from": u, "to": v, "id": f"{u}--{v}"})

        return {"nodes": nodes, "edges": edges}

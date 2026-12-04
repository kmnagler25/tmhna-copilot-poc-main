import sqlite3
import json
from datetime import datetime
from database import DB_NAME

def diagnose_fault(truck_id: str):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    eq = c.execute("SELECT * FROM equipment WHERE truck_id = ?", (truck_id,)).fetchone()
    if not eq:
        conn.close()
        return None

    kg = c.execute("SELECT * FROM knowledge_graph WHERE source_part = ?", (eq["failed_part"],)).fetchone()
    stock = c.execute("SELECT * FROM inventory WHERE part_id = ?", (kg["substitute_part"],)).fetchall()
    conn.close()

    return {
        "equipment": dict(eq),
        "graph_match": dict(kg),
        "stock": [dict(s) for s in stock],
        "requires_dual_signoff": kg["unit_price"] >= 2500.00
    }

def execute_sap_order(user_id: str, sap_role: str, diagnosis: dict, source_dc: str):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    sub_part = diagnosis["graph_match"]["substitute_part"]
    price = diagnosis["graph_match"]["unit_price"]
    truck_id = diagnosis["equipment"]["truck_id"]
    fault = diagnosis["equipment"]["fault_code"]
    orig_part = diagnosis["equipment"]["failed_part"]

    # Decrement stock in Clean S/4HANA mock table
    c.execute("UPDATE inventory SET qty = qty - 1 WHERE part_id = ? AND warehouse = ? AND qty > 0", (sub_part, source_dc))

    order_id = f"SVC-ORD-{datetime.now().strftime('%H%M%S')}"
    audit_id = f"AUD-2026-{datetime.now().strftime('%m%d-%H%M%S')}"

    audit_payload = {
        "audit_id": audit_id,
        "timestamp_utc": datetime.utcnow().isoformat() + "Z",
        "identity": {"entra_user": user_id, "sap_propagated_role": sap_role},
        "trigger": {"truck_id": truck_id, "fault_code": fault},
        "datasphere_graph_resolution": {
            "requested_part": orig_part,
            "relationship": "COMPATIBLE_SUBSTITUTE_FOR",
            "resolved_part": sub_part,
            "confidence": "1.0 (Deterministic Ontology)"
        },
        "governance_gate": {
            "order_total_usd": price,
            "tier": "Tier 1 (<$2,500 Single Approval)" if price < 2500 else "Tier 2 (>=$2,500 Dual Sign-Off)",
            "human_approved": True
        },
        "sap_s4hana_commit": {
            "odata_service": "OP_SERVICEORDER_0001",
            "service_order_id": order_id,
            "fulfillment_dc": source_dc,
            "core_modification": "NONE (Clean-Core Standard API)"
        }
    }

    c.execute("INSERT INTO audit_log VALUES (?, ?, ?)", (audit_id, audit_payload["timestamp_utc"], json.dumps(audit_payload)))
    conn.commit()
    conn.close()
    return audit_payload
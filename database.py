import sqlite3
import json
from datetime import datetime

DB_NAME = "tmhna_poc.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # 1. Equipment & Telematics Faults
    c.execute("""CREATE TABLE IF NOT EXISTS equipment (
        truck_id TEXT PRIMARY KEY,
        brand TEXT,
        location TEXT,
        fault_code TEXT,
        failed_part TEXT,
        warranty_status TEXT
    )""")

    # 2. Federated Knowledge Graph (SAP Datasphere Virtual Mapping)
    c.execute("""CREATE TABLE IF NOT EXISTS knowledge_graph (
        source_part TEXT PRIMARY KEY,
        source_brand TEXT,
        relationship TEXT,
        substitute_part TEXT,
        substitute_brand TEXT,
        description TEXT,
        unit_price REAL
    )""")

    # 3. Warehouse Inventory (SAP S/4HANA Stock)
    c.execute("""CREATE TABLE IF NOT EXISTS inventory (
        part_id TEXT,
        warehouse TEXT,
        qty INTEGER,
        PRIMARY KEY (part_id, warehouse)
    )""")

    # 4. Immutable JSON Audit Log
    c.execute("""CREATE TABLE IF NOT EXISTS audit_log (
        audit_id TEXT PRIMARY KEY,
        timestamp TEXT,
        payload TEXT
    )""")

    # Seed Data
    c.execute("INSERT OR IGNORE INTO equipment VALUES ('#R-402', 'Raymond', 'Syracuse, NY', '#HYD99', '#RY-884', 'Active - Covered')")
    c.execute("INSERT OR IGNORE INTO equipment VALUES ('#R-815', 'Raymond', 'Syracuse, NY', '#DRV44', '#RY-990', 'Active - Covered')")

    c.execute("INSERT OR IGNORE INTO knowledge_graph VALUES ('#RY-884', 'Raymond', 'COMPATIBLE_SUBSTITUTE_FOR', '#TY-884', 'TMH', 'Hydraulic Control Valve Assembly', 1420.00)")
    c.execute("INSERT OR IGNORE INTO knowledge_graph VALUES ('#RY-990', 'Raymond', 'COMPATIBLE_SUBSTITUTE_FOR', '#TY-990', 'TMH', 'Heavy-Duty Traction Drive Motor', 3250.00)")

    c.executemany("INSERT OR IGNORE INTO inventory VALUES (?, ?, ?)", [
        ('#RY-884', 'Syracuse, NY', 0),
        ('#TY-884', 'Syracuse, NY', 0),
        ('#TY-884', 'Columbus, IN', 6),
        ('#RY-990', 'Syracuse, NY', 0),
        ('#TY-990', 'Columbus, IN', 3),
    ])

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database seeded successfully.")

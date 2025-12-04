#!/usr/bin/env python3
"""
etl/fill_platforms.py

Find platform_ids referenced in sample_platform that are missing from platforms,
and insert minimal placeholder rows into platforms so referential integrity exists.
"""

import sqlite3
import yaml
import os

def load_config(path="etl/config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)

def main(cfg_path="etl/config.yaml"):
    cfg = load_config(cfg_path)
    db_path = cfg["database"]["path"]
    if not os.path.exists(db_path):
        print("Database not found at:", db_path)
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # find distinct platform_ids referenced but not present in platforms
    cur.execute("""
        SELECT DISTINCT sp.platform_id
        FROM sample_platform sp
        LEFT JOIN platforms p ON sp.platform_id = p.platform_id
        WHERE p.platform_id IS NULL
    """)
    missing = [r[0] for r in cur.fetchall() if r[0] is not None]

    if not missing:
        print("No missing platform_ids found. Nothing to do.")
        conn.close()
        return

    print("Found missing platform_ids:", missing)

    # insert minimal rows
    inserted = []
    for pid in missing:
        try:
            cur.execute("""
                INSERT INTO platforms (platform_id, title, manufacturer, organism, metadata)
                VALUES (?, ?, ?, ?, ?)
            """, (pid, "", "", "", ""))
            inserted.append(pid)
        except sqlite3.IntegrityError:
            # already inserted by another process/thread — ignore
            pass

    conn.commit()
    print(f"Inserted {len(inserted)} platform rows: {inserted}")
    conn.close()

if __name__ == "__main__":
    main()

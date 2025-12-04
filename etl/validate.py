#!/usr/bin/env python3
"""
etl/validate.py

Run simple integrity checks on db/biodatahub.db and print summaries.
Checks:
  - samples referencing non-existent studies
  - sample_platform entries referencing missing platforms
  - studies with multiple organisms across samples (heuristic)
  - duplicate primary keys (study_id, sample_id)
"""

import sqlite3
import yaml
import os

def load_config(path="etl/config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)

def run_checks(db_path):
    if not os.path.exists(db_path):
        print("Database not found at:", db_path)
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 1) samples without study
    cur.execute("""
        SELECT sample_id FROM samples
        WHERE study_id NOT IN (SELECT study_id FROM studies)
    """)
    missing_study = [r[0] for r in cur.fetchall()]

    # 2) sample_platform references where platform not present
    cur.execute("""
        SELECT sample_id, platform_id FROM sample_platform
        WHERE platform_id NOT IN (SELECT platform_id FROM platforms)
    """)
    missing_platform = cur.fetchall()

    # 3) organism list per study (distinct organisms seen in samples)
    cur.execute("""
        SELECT study_id, GROUP_CONCAT(DISTINCT organism) FROM samples GROUP BY study_id
    """)
    orgs = cur.fetchall()

    # 4) check duplicate primary keys
    dup_checks = {}
    for table, col in [("studies", "study_id"), ("samples", "sample_id")]:
        cur.execute(f"SELECT {col}, COUNT(*) FROM {table} GROUP BY {col} HAVING COUNT(*)>1")
        dup_checks[table] = cur.fetchall()

    conn.close()

    # Print summary
    print("=== Validation summary ===\n")
    print(f"Total studies checked: {len(orgs)}")
    print(f"Samples referencing missing study entries: {len(missing_study)}")
    if missing_study:
        print(" Example missing samples (up to 10):", missing_study[:10])
    print()
    print(f"sample_platform rows referencing missing platforms: {len(missing_platform)}")
    if missing_platform:
        print(" Example (sample_id, platform_id) rows (up to 10):")
        for r in missing_platform[:10]:
            print(" ", r)
    print()
    print("Organisms per study (distinct organisms found in samples):")
    for s, o in orgs:
        print(f"  {s} -> {o}")
    print()
    print("Duplicate primary-key checks:")
    for t, rows in dup_checks.items():
        print(f"  {t}: {len(rows)} duplicates")
        if rows:
            for r in rows[:10]:
                print("    ", r)
    print("\nValidation finished.")
    return {
        "missing_study": missing_study,
        "missing_platform": missing_platform,
        "organisms": orgs,
        "duplicates": dup_checks
    }

if __name__ == "__main__":
    cfg = load_config()
    run_checks(cfg["database"]["path"])

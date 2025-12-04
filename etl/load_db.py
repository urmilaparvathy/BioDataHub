#!/usr/bin/env python3
"""
etl/load_db.py

Initializes the SQLite DB using models/schema.sql and loads processed CSVs
(studies, samples, platforms, sample_platform) into the database.
"""

import os
import yaml
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, text

def load_config(path="etl/config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)

def init_db(db_path, schema_path="models/schema.sql"):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    with open(schema_path, "r") as f:
        sql = f.read()
    conn.executescript(sql)
    conn.commit()
    conn.close()
    print(f"Initialized DB schema at: {db_path}")

def load_csv_to_db(db_path, processed_dir):
    engine = create_engine(f"sqlite:///{db_path}", future=True)
    mapping = {
        "studies.csv": "studies",
        "samples.csv": "samples",
        "platforms.csv": "platforms",
        "sample_platform.csv": "sample_platform"
    }

    for fname, table in mapping.items():
        path = os.path.join(processed_dir, fname)
        if os.path.exists(path):
            df = pd.read_csv(path)
            if df.empty:
                print(f"{fname} exists but is empty — skipping.")
                continue
            # For safety: replace NaN with None so SQLite gets NULLs
            df = df.where(pd.notnull(df), None)
            # Append rows (schema already created)
            df.to_sql(table, con=engine, if_exists="append", index=False)
            print(f"Loaded {len(df)} rows into table `{table}` from {fname}")
        else:
            print(f"{path} not found — skipping {table}")

def main(config_path="etl/config.yaml"):
    cfg = load_config(config_path)
    db_path = cfg["database"]["path"]
    processed_dir = cfg["geo"]["processed_dir"]

    init_db(db_path)
    load_csv_to_db(db_path, processed_dir)
    print("Database creation & loading finished.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
biodatahub.cli

Entry point for the BioDataHub console script. This wraps the ETL scripts
already in the repo (etl/*.py) so users can run `biodatahub <subcommand>`.
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # project root

def run_cmd(cmd, check=True):
    print(f"\n>>> Running: {' '.join(cmd)} (cwd={ROOT})")
    r = subprocess.run(cmd, cwd=str(ROOT))
    if check and r.returncode != 0:
        print(f"Command failed with exit code {r.returncode}: {' '.join(cmd)}")
        sys.exit(r.returncode)

def cmd_fetch(args):
    run_cmd([sys.executable, "etl/fetch_geo.py"])

def cmd_clean(args):
    run_cmd([sys.executable, "etl/clean_geo.py"])

def cmd_load(args):
    run_cmd([sys.executable, "etl/load_db.py"])

def cmd_validate(args):
    run_cmd([sys.executable, "etl/validate.py"])

def cmd_fill_platforms(args):
    run_cmd([sys.executable, "etl/fill_platforms.py"])

def cmd_run_all(args):
    # full pipeline in order
    steps = [
        ("fetch", cmd_fetch),
        ("clean", cmd_clean),
        ("load", cmd_load),
        ("fill-platforms", cmd_fill_platforms),
        ("validate", cmd_validate),
    ]
    for name, func in steps:
        print(f"\n=== STEP: {name} ===")
        func(args)

def main(argv=None):
    p = argparse.ArgumentParser(prog="biodatahub", description="BioDataHub CLI — ETL wrapper")
    sub = p.add_subparsers(title="subcommands", dest="command", required=True)

    sub.add_parser("fetch", help="Fetch GEO series (runs etl/fetch_geo.py)")
    sub.add_parser("clean", help="Clean GEO raw files into CSVs (runs etl/clean_geo.py)")
    sub.add_parser("load", help="Load processed CSVs into SQLite (runs etl/load_db.py)")
    sub.add_parser("validate", help="Run validation checks (runs etl/validate.py)")
    sub.add_parser("fill-platforms", help="Backfill missing platforms into DB (runs etl/fill_platforms.py)")
    sub.add_parser("run-all", help="Run fetch → clean → load → fill-platforms → validate")

    args = p.parse_args(argv)

    if args.command == "fetch":
        cmd_fetch(args)
    elif args.command == "clean":
        cmd_clean(args)
    elif args.command == "load":
        cmd_load(args)
    elif args.command == "validate":
        cmd_validate(args)
    elif args.command == "fill-platforms":
        cmd_fill_platforms(args)
    elif args.command == "run-all":
        cmd_run_all(args)
    else:
        p.print_help()

# allow "python -m biodatahub.cli" to work too
if __name__ == "__main__":
    main()

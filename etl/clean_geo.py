#!/usr/bin/env python3
"""
etl/clean_geo.py

Reads GEO series using GEOparse (from raw_dir or by re-parsing),
extracts flattened study / sample / platform metadata, and writes CSVs
to the processed_dir defined in etl/config.yaml.

Outputs:
  data/processed/studies.csv
  data/processed/samples.csv
  data/processed/platforms.csv
  data/processed/sample_platform.csv
"""

import os
import json
import yaml
import pandas as pd
import GEOparse
from tqdm import tqdm

def load_config(path="etl/config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)

def safe_first(d, key):
    """Return the first element of metadata key if list, else the value or None."""
    if not d:
        return None
    v = d.get(key)
    if v is None:
        return None
    if isinstance(v, list):
        return v[0] if v else None
    return v

def extract_from_gse(gse_obj, gse_accession=None):
    """Return (study_dict, samples_list, platforms_list, sample_platform_list)."""
    # Use the accession passed from the caller as the canonical study_id.
    # This avoids relying on attributes that may not exist on the GSE object.
    study = {
        "study_id": gse_accession if gse_accession else "",
        "title": safe_first(gse_obj.metadata, "title") or "",
        "summary": safe_first(gse_obj.metadata, "summary") or "",
        "overall_design": safe_first(gse_obj.metadata, "overall_design") or "",
        "submission_date": safe_first(gse_obj.metadata, "submission_date") or "",
        "metadata": json.dumps(gse_obj.metadata)
    }

    # infer organism(s) from samples if present
    organisms = set()
    for gsm in gse_obj.gsms.values():
        org = safe_first(gsm.metadata, "organism_ch1") or safe_first(gsm.metadata, "organism")
        if org:
            organisms.add(org)
    study["organism"] = ";".join(sorted(organisms)) if organisms else ""

    samples = []
    for gsm_id, gsm in gse_obj.gsms.items():
        s = {
            "sample_id": gsm_id,
            "study_id": gse_accession if gse_accession else "",
            "title": safe_first(gsm.metadata, "title") or "",
            "source_name": safe_first(gsm.metadata, "source_name_ch1")
                           or safe_first(gsm.metadata, "source_name") or "",
            "organism": safe_first(gsm.metadata, "organism_ch1")
                        or safe_first(gsm.metadata, "organism") or ""
        }
        # characteristics_ch1 is often a list
        chars = gsm.metadata.get("characteristics_ch1") or gsm.metadata.get("characteristics")
        if isinstance(chars, list):
            s["characteristics"] = "; ".join(chars)
        else:
            s["characteristics"] = chars or ""
        s["metadata"] = json.dumps(gsm.metadata)
        samples.append(s)

    platforms = []
    for gpl_id, gpl in gse_obj.gpls.items():
        p = {
            "platform_id": gpl_id,
            "title": safe_first(gpl.metadata, "title") or "",
            "manufacturer": safe_first(gpl.metadata, "manufacturer") or "",
            "organism": safe_first(gpl.metadata, "organism") or "",
            "metadata": json.dumps(gpl.metadata)
        }
        platforms.append(p)

    sample_platform = []
    for gsm_id, gsm in gse_obj.gsms.items():
        # try common metadata keys for platform
        platform_field = gsm.metadata.get("platform_id") or gsm.metadata.get("platform")
        if platform_field:
            if isinstance(platform_field, list):
                for pf in platform_field:
                    sample_platform.append({"sample_id": gsm_id, "platform_id": pf})
            else:
                sample_platform.append({"sample_id": gsm_id, "platform_id": platform_field})

    return study, samples, platforms, sample_platform

def run(config_path="etl/config.yaml"):
    cfg = load_config(config_path)
    raw_dir = cfg["geo"]["raw_dir"]
    processed_dir = cfg["geo"]["processed_dir"]
    os.makedirs(processed_dir, exist_ok=True)

    studies = []
    samples = []
    platforms = []
    sample_platform = []

       # iterate the series listed in config
    for gse in cfg["geo"]["series"]:
        try:
            gse_obj = GEOparse.get_GEO(geo=gse, destdir=raw_dir, how="quick")
        except Exception as e:
            print(f"[WARN] Could not load {gse} via GEOparse: {e}")
            continue

        # pass the GSE accession explicitly
        st, ss, ps, sp = extract_from_gse(gse_obj, gse)

        studies.append(st)
        samples.extend(ss)
        platforms.extend(ps)
        sample_platform.extend(sp)


    # Create DataFrames and deduplicate
    if studies:
        df_st = pd.DataFrame(studies).drop_duplicates(subset=["study_id"])
    else:
        df_st = pd.DataFrame(columns=["study_id","title","summary","overall_design","submission_date","organism","metadata"])

    if samples:
        df_s = pd.DataFrame(samples).drop_duplicates(subset=["sample_id"])
    else:
        df_s = pd.DataFrame(columns=["sample_id","study_id","title","source_name","organism","characteristics","metadata"])

    if platforms:
        df_p = pd.DataFrame(platforms).drop_duplicates(subset=["platform_id"])
    else:
        df_p = pd.DataFrame(columns=["platform_id","title","manufacturer","organism","metadata"])

    if sample_platform:
        df_sp = pd.DataFrame(sample_platform).drop_duplicates()
    else:
        df_sp = pd.DataFrame(columns=["sample_id","platform_id"])

    # write CSVs
    df_st.to_csv(os.path.join(processed_dir, "studies.csv"), index=False)
    df_s.to_csv(os.path.join(processed_dir, "samples.csv"), index=False)
    df_p.to_csv(os.path.join(processed_dir, "platforms.csv"), index=False)
    df_sp.to_csv(os.path.join(processed_dir, "sample_platform.csv"), index=False)

    print("Wrote processed CSVs to:", processed_dir)
    print(f"studies: {len(df_st)}, samples: {len(df_s)}, platforms: {len(df_p)}, sample_platform rows: {len(df_sp)}")

if __name__ == "__main__":
    run()

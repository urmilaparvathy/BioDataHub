import os
import yaml
from tqdm import tqdm
import GEOparse

def load_config(path="etl/config.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)

def fetch_series(series_list, raw_dir):
    os.makedirs(raw_dir, exist_ok=True)
    for gse in tqdm(series_list, desc="Fetching GSE series"):
        try:
            GEOparse.get_GEO(geo=gse, destdir=raw_dir, how="quick")
            print(f"Successfully fetched: {gse}")
        except Exception as e:
            print(f"Failed to fetch {gse}: {e}")

def main():
    cfg = load_config()
    series = cfg["geo"]["series"]
    raw_dir = cfg["geo"]["raw_dir"]
    fetch_series(series, raw_dir)

if __name__ == "__main__":
    main()

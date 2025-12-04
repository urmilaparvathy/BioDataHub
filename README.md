# BioDataHub

BioDataHub is a small project for organising GEO (Gene Expression Omnibus) metadata into a structured SQLite database.  
The idea is to download a GEO Series (GSE), extract the study and sample information, clean it, and store everything in a format that is easy to query.

I added a simple command-line script so that the whole process can be run without typing long Python commands every time.
## Running the CLI

The project includes a small script that wraps the ETL steps so they can be run easily from the command line.

To see the available commands:
python scripts/biodatahub.py --help

The main commands are:

python scripts/biodatahub.py fetch
python scripts/biodatahub.py clean
python scripts/biodatahub.py load
python scripts/biodatahub.py validate
python scripts/biodatahub.py run-all

## Project structure

This is roughly how the project is organised:

```
BioDataHub/
├─ data/
│  ├─ raw/
│  └─ processed/
├─ db/
│  └─ biodatahub.db
├─ etl/
│  ├─ config.yaml
│  ├─ fetch_geo.py
│  ├─ clean_geo.py
│  ├─ load_db.py
│  ├─ validate.py
│  ├─ fill_platforms.py
├─ models/
│  └─ schema.sql
├─ scripts/
│  └─ biodatahub.py
└─ README.md
```

The `etl/` folder contains the Python scripts for downloading, cleaning, loading, and checking the data.  
The CLI is in `scripts/`.  
The SQLite database is stored in `db/`.



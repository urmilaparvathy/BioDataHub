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

## Basic usage

After running the pipeline, the database file is created in `db/biodatahub.db`.  
You can open it using sqlite:

sqlite3 -header -column db/biodatahub.db

sql
Copy code

A few simple queries:

```sql
SELECT COUNT(*) FROM studies;
SELECT COUNT(*) FROM samples;

SELECT study_id, COUNT(*)
FROM samples
GROUP BY study_id;

SELECT sample_id, organism
FROM samples
LIMIT 10;

## Install and use

To install the project in editable mode:

pip install -e .

This creates a command called `biodatahub` inside the virtual environment.

To see the available commands:
biodatahub --help


Typical usage:



biodatahub fetch
biodatahub clean
biodatahub load
biodatahub validate
biodatahub run-all


`run-all` runs the full pipeline from downloading GEO data to building and checking the database.



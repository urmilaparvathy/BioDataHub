PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS platforms (
    platform_id TEXT PRIMARY KEY,    -- GPL accession
    title TEXT,
    manufacturer TEXT,
    organism TEXT,
    metadata TEXT
);

CREATE TABLE IF NOT EXISTS studies (
    study_id TEXT PRIMARY KEY,       -- GSE accession
    title TEXT,
    summary TEXT,
    overall_design TEXT,
    submission_date TEXT,
    organism TEXT,
    metadata TEXT
);

CREATE TABLE IF NOT EXISTS samples (
    sample_id TEXT PRIMARY KEY,      -- GSM accession
    study_id TEXT NOT NULL,
    title TEXT,
    source_name TEXT,
    organism TEXT,
    characteristics TEXT,
    metadata TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(study_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sample_platform (
    sample_id TEXT,
    platform_id TEXT,
    PRIMARY KEY (sample_id, platform_id),
    FOREIGN KEY (sample_id) REFERENCES samples(sample_id) ON DELETE CASCADE,
    FOREIGN KEY (platform_id) REFERENCES platforms(platform_id) ON DELETE CASCADE
);

-- placeholder tables for future extensions
CREATE TABLE IF NOT EXISTS genes (
    ensembl_id TEXT PRIMARY KEY,
    symbol TEXT,
    biotype TEXT,
    chromosome TEXT,
    start_pos INTEGER,
    end_pos INTEGER,
    strand TEXT,
    metadata TEXT
);

CREATE TABLE IF NOT EXISTS gene_disease_assoc (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ensembl_id TEXT,
    disease_id TEXT,
    disease_name TEXT,
    score REAL,
    metadata TEXT,
    FOREIGN KEY (ensembl_id) REFERENCES genes(ensembl_id)
);

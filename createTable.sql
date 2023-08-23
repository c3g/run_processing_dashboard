CREATE TABLE IF NOT EXISTS runs (
    run_id varchar(20),
    instrument varchar(20),
    flowcell varchar(20),
    seqtype varchar(20),
    seqdate date,
    PRIMARY KEY (run_id)
    );

CREATE TABLE IF NOT EXISTS project_entry (
    entry_id varchar(20),
    project_id varchar(20),
    run_id varchar(20),
    avgDepth numeric,
    avgDup numeric,
    avgQ30 numeric,
    avgYield numeric,
    numSamples integer,
    sumBases bigint,
    avgVCFDepth numeric,
    PRIMARY KEY (entry_id),
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
    );
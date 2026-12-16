-- MySQL schema for the LFP electrode coating line
-- Load coating_runs.csv into the runs table after creating this schema.

CREATE DATABASE IF NOT EXISTS lfp_coating;
USE lfp_coating;

CREATE TABLE IF NOT EXISTS runs (
    run_id              INT PRIMARY KEY,
    day                 INT NOT NULL,
    shift               CHAR(1) NOT NULL,
    slurry_viscosity_cP DECIMAL(8,2) NOT NULL,
    solids_pct          DECIMAL(6,3) NOT NULL,
    coating_speed_mpm   DECIMAL(6,2) NOT NULL,
    oven_temp_C         DECIMAL(6,2) NOT NULL,
    coat_weight_gsm     DECIMAL(6,2) NOT NULL,
    in_spec             TINYINT(1) NOT NULL,
    scrap               TINYINT(1) NOT NULL
);

CREATE INDEX idx_runs_day ON runs(day);
CREATE INDEX idx_runs_shift ON runs(shift);

-- Daily yield view used by the SPC dashboard
CREATE OR REPLACE VIEW daily_yield AS
SELECT
    day,
    COUNT(*)                   AS runs,
    AVG(coat_weight_gsm)       AS mean_gsm,
    MAX(coat_weight_gsm) - MIN(coat_weight_gsm) AS range_gsm,
    AVG(scrap) * 100           AS scrap_pct
FROM runs
GROUP BY day;

-- Example query: days beyond the Phase I X-bar limits (177.64 - 181.94 gsm)
-- SELECT day, mean_gsm, scrap_pct
-- FROM daily_yield
-- WHERE mean_gsm > 181.94 OR mean_gsm < 177.64
-- ORDER BY day;

-- PharmaRep AI — core schema
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS doctors (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    specialty   VARCHAR(128) NOT NULL,
    city        VARCHAR(128) NOT NULL,
    tier        VARCHAR(32) NOT NULL DEFAULT 'standard'
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id          SERIAL PRIMARY KEY,
    doctor_id   INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE,
    drug_name   VARCHAR(255) NOT NULL,
    date        DATE NOT NULL,
    quantity    INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_prescriptions_doctor_date ON prescriptions(doctor_id, date DESC);
CREATE INDEX IF NOT EXISTS idx_prescriptions_drug ON prescriptions(drug_name);
CREATE INDEX IF NOT EXISTS idx_prescriptions_date ON prescriptions(date DESC);

CREATE TABLE IF NOT EXISTS visits (
    id          SERIAL PRIMARY KEY,
    rep_id      VARCHAR(64) NOT NULL,
    doctor_id   INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE,
    visit_date  DATE NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_visits_doctor ON visits(doctor_id);
CREATE INDEX IF NOT EXISTS idx_visits_rep ON visits(rep_id);
CREATE INDEX IF NOT EXISTS idx_visits_date ON visits(visit_date DESC);

CREATE TABLE IF NOT EXISTS territory_sales (
    id          SERIAL PRIMARY KEY,
    territory   VARCHAR(128) NOT NULL,
    revenue     NUMERIC(14, 2) NOT NULL,
    date        DATE NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_territory_sales_territory_date ON territory_sales(territory, date DESC);

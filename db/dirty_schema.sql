-- Smart Social Network: dirty (raw) tables for the cleaning report.
-- Safe to re-run.
--
-- These tables hold deliberately bad rows. The columns are TEXT and have NO
-- constraints on purpose: a blank name, a non-numeric id, a NULL, a duplicate,
-- a reversed duplicate, a self-link or an unknown user must be storable here,
-- so that src/loader.py can find them and list them in the cleaning report.
-- (The real tables, users and friendships, reject all of these; see schema.sql.)
--
-- row_id numbers the rows in insertion order. The loader uses it in place of a
-- CSV line number: report entries look like (row_id, reason).

CREATE TABLE IF NOT EXISTS public.dirty_users (
    row_id SERIAL PRIMARY KEY,
    id     TEXT,
    name   TEXT
);

CREATE TABLE IF NOT EXISTS public.dirty_friendships (
    row_id SERIAL PRIMARY KEY,
    id_a   TEXT,
    id_b   TEXT
);

-- Dirty-data staging schema for the Smart Social Network.
-- These tables intentionally do NOT enforce production users/friendships
-- constraints: malformed, duplicate, and invalid source rows must be preserved
-- so the Python cleaning logic can inspect and report them.
--
-- Safe to re-run. This does not modify public.users or public.friendships.

CREATE TABLE IF NOT EXISTS public.dirty_users (
    row_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id TEXT,
    name TEXT
);

CREATE TABLE IF NOT EXISTS public.dirty_friendships (
    row_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_a TEXT,
    id_b TEXT
);

-- row_id preserves source order and gives each raw row a stable identifier.

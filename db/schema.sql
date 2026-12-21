-- Smart Social Network: PostgreSQL schema for Neon.
-- Each friendship is an undirected edge stored once, smaller ID first.

CREATE TABLE IF NOT EXISTS public.users (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    CONSTRAINT users_name_not_blank CHECK (length(btrim(name)) > 0)
);

CREATE TABLE IF NOT EXISTS public.friendships (
    user_id_1 INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    user_id_2 INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT friendships_pkey PRIMARY KEY (user_id_1, user_id_2),
    CONSTRAINT friendships_no_self_link CHECK (user_id_1 <> user_id_2),
    CONSTRAINT friendships_canonical_order CHECK (user_id_1 < user_id_2)
);

CREATE INDEX IF NOT EXISTS friendships_user_id_2_idx
    ON public.friendships (user_id_2);

-- ---------------------------------------------------------------------------
-- Upgrades (safe to re-run; apply to existing databases too)
-- ---------------------------------------------------------------------------

-- Case-insensitive name-prefix search: WHERE lower(name) LIKE lower('ab%').
-- text_pattern_ops lets PostgreSQL use the index for LIKE 'prefix%' under any collation.
CREATE INDEX IF NOT EXISTS users_name_lower_prefix_idx
    ON public.users (lower(name) text_pattern_ops);

-- Keep names a sensible size (src/database.py enforces the same 200 limit).
-- NOT VALID: checked for new/updated rows only, so existing data can never
-- make this script fail. Run VALIDATE CONSTRAINT later if you want a full check.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'users_name_max_length'
          AND conrelid = 'public.users'::regclass
    ) THEN
        ALTER TABLE public.users
            ADD CONSTRAINT users_name_max_length
            CHECK (char_length(name) <= 200) NOT VALID;
    END IF;
END $$;

-- Dismissed suggestions: a user hid this person from their recommendations.
CREATE TABLE IF NOT EXISTS public.dismissed (
    user_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    dismissed_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    CONSTRAINT dismissed_pkey PRIMARY KEY (user_id, dismissed_id),
    CONSTRAINT dismissed_no_self CHECK (user_id <> dismissed_id)
);
-- Dirty sample dataset matching data/dirty_users.csv and
-- data/dirty_friendships.csv.
--
-- Re-runnable: replaces ONLY the contents of the two dirty staging tables.
-- It does not touch public.users or public.friendships.
--
-- Values are TEXT deliberately so invalid IDs and blank names survive
-- insertion and can be rejected/reported by the Python cleaning layer.

BEGIN;

TRUNCATE TABLE public.dirty_friendships, public.dirty_users RESTART IDENTITY;

INSERT INTO public.dirty_users (id, name) VALUES
    ('1', 'Abel Tadesse'),
    ('2', 'Ruth Kebede'),
    ('3', 'Liya Daniel'),
    ('4', 'Selam Bekele'),
    ('5', 'Dawit Alemu'),
    ('6', '');

INSERT INTO public.dirty_friendships (id_a, id_b) VALUES
    ('1', '2'),
    ('1', '3'),
    ('2', '4'),
    ('3', '4'),
    ('2', '5'),
    ('1', '2'),
    ('2', '1'),
    ('4', '4'),
    ('1', '99'),
    ('6', '1');

COMMIT;

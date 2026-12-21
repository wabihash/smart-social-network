-- Same content as data/dirty_users.csv and data/dirty_friendships.csv.
-- Safe to re-run: it empties both tables and restarts row_id at 1 first, so
-- the cleaning report always lists the same row numbers.

TRUNCATE public.dirty_users, public.dirty_friendships RESTART IDENTITY;

INSERT INTO public.dirty_users (id, name) VALUES
    ('1', 'Abel Tadesse'),
    ('2', 'Ruth Kebede'),
    ('3', 'Liya Daniel'),
    ('4', 'Selam Bekele'),
    ('5', 'Dawit Alemu'),
    ('6', '');                      -- row 6: blank name

INSERT INTO public.dirty_friendships (id_a, id_b) VALUES
    ('1', '2'),
    ('1', '3'),
    ('2', '4'),
    ('3', '4'),
    ('2', '5'),
    ('1', '2'),                     -- row 6: duplicate of row 1
    ('2', '1'),                     -- row 7: reversed duplicate of row 1
    ('4', '4'),                     -- row 8: self-link
    ('1', '99'),                    -- row 9: unknown user 99
    ('6', '1');                     -- row 10: user 6 was dropped (blank name)

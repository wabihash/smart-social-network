-- Clean five-user sample dataset (same content as data/users.csv and
-- data/friendships.csv). Safe to re-run: existing IDs/pairs are skipped.

INSERT INTO public.users (id, name) VALUES
    (1, 'Abel Tadesse'),
    (2, 'Ruth Kebede'),
    (3, 'Liya Daniel'),
    (4, 'Selam Bekele'),
    (5, 'Dawit Alemu')
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.friendships (user_id_1, user_id_2) VALUES
    (1, 2),
    (1, 3),
    (2, 4),
    (3, 4),
    (2, 5)
ON CONFLICT (user_id_1, user_id_2) DO NOTHING;
INSERT INTO public.dismissed (user_id, dismissed_id) VALUES
    (1, 5)
ON CONFLICT DO NOTHING;
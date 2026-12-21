-- Repeatable demonstration data. Demo password for all eight accounts:
-- SocialDemo2026! (PBKDF2-HMAC-SHA256 via src/password_utils.py).

INSERT INTO public.users (id, name, email, password_hash, bio) VALUES
    (1, 'Abel Tadesse',   'abel@example.com',  'pbkdf2_sha256$600000$G/g2Rry6toP3WAsdvwNOXA==$o+ygq0Eu4T8bX+8KmHSx7mWbhbXOTzEkC0aCn9URgwo=', ''),
    (2, 'Ruth Kebede',    'ruth@example.com',  'pbkdf2_sha256$600000$6fvO1b1jG2gbdDRatFEVrQ==$5bCz+BG2/0/UbcHbv9MA6+mAWkx8lWG8V2Ehs7cfK8s=', ''),
    (3, 'Liya Daniel',    'liya@example.com',  'pbkdf2_sha256$600000$3l4xppDYpXxW7NGt8S3xNg==$fBuWIpYnICNbpg3Ou6wHkA0pNOGmn2KC+TkCa0vMCjs=', ''),
    (4, 'Selam Bekele',   'selam@example.com', 'pbkdf2_sha256$600000$ZBqRBqyKXrM6xTXkqju4lg==$RLYya0tIcE2UgG9fLWpciOBy8m2r3cFt+cs6+2bG364=', ''),
    (5, 'Dawit Alemu',    'dawit@example.com', 'pbkdf2_sha256$600000$zEPG8jQ7cc5mV8ddp40b6w==$Olmw3KYV3YfUeDFlYhqZ6AMMLwaYwsZR8EfSY6rTtwg=', ''),
    (6, 'Abenet Kassa',   'abenet@example.com','pbkdf2_sha256$600000$mOHjK4Vc40++DrOMYrP6LA==$E9GHFVwhUpeKXc8Z3V1qzZIX2XYSY+2xPmGIFGznK2g=', ''),
    (7, 'Abigail Mekonnen','abigail@example.com','pbkdf2_sha256$600000$jRHTh4VOitNZov6+hHAfOQ==$d0VKPx4125JHPE02h2QQibB1xLf/FQ/1a5KQudn7tbI=', ''),
    (8, 'Abraham Desta',  'abraham@example.com','pbkdf2_sha256$600000$Z8LDAQwpyKH4QWPpZ87IEQ==$n1O9gnyK0dqz86qB8pE7AY3QPyQkPap6TzO6P588EVE=', '')
ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    email = COALESCE(public.users.email, EXCLUDED.email),
    password_hash = COALESCE(public.users.password_hash, EXCLUDED.password_hash),
    bio = COALESCE(public.users.bio, EXCLUDED.bio);

-- Keep the identity sequence ahead of the explicitly seeded IDs.
SELECT setval(
    pg_get_serial_sequence('public.users', 'id'),
    GREATEST((SELECT COALESCE(MAX(id), 1) FROM public.users), 1),
    TRUE
);

-- Five-user demonstration network. New users (6-8) intentionally have no friends.
INSERT INTO public.friendships (user_id_1, user_id_2) VALUES
    (1, 2), (1, 3), (2, 4), (3, 4), (2, 5)
ON CONFLICT (user_id_1, user_id_2) DO NOTHING;

-- Remove the three obsolete/bad demonstration records requested by the team.
DELETE FROM public.friend_requests
WHERE from_id = 1 AND to_id = 5 AND status = 'pending';

DELETE FROM public.notifications
WHERE user_id = 1
  AND lower(rtrim(message, '.')) = 'ruth sent you a friend request';

DELETE FROM public.dismissed
WHERE user_id = 1 AND dismissed_id = 5;

-- Abenet and Abigail each send Abel a pending request.
INSERT INTO public.friend_requests (from_id, to_id, status)
SELECT sample.from_id, 1, 'pending'
FROM (VALUES (6), (7)) AS sample(from_id)
WHERE NOT EXISTS (
    SELECT 1 FROM public.friend_requests existing
    WHERE existing.from_id = sample.from_id
      AND existing.to_id = 1
      AND existing.status = 'pending'
);

INSERT INTO public.notifications (user_id, actor_id, message, "read")
SELECT 1, sample.actor_id, sample.message, FALSE
FROM (VALUES
    (6, 'Abenet Kassa sent you a friend request.'),
    (7, 'Abigail Mekonnen sent you a friend request.')
) AS sample(actor_id, message)
WHERE NOT EXISTS (
    SELECT 1 FROM public.notifications existing
    WHERE existing.user_id = 1
      AND existing.actor_id = sample.actor_id
      AND existing.message = sample.message
);

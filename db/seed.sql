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

-- Friend-request examples. Re-running the seed does not add duplicate rows.
INSERT INTO public.friend_requests (from_id, to_id, status) VALUES
    (1, 5, 'pending'),
    (3, 5, 'accepted'),
    (4, 1, 'declined')
ON CONFLICT DO NOTHING;

-- Notification examples. The NOT EXISTS check makes this section repeatable
-- without imposing a uniqueness rule on real notification events.
INSERT INTO public.notifications (user_id, message, "read")
SELECT sample.user_id, sample.message, sample.is_read
FROM (VALUES
    (1, 'Ruth sent you a friend request.', FALSE),
    (1, 'Liya accepted your friend request.', TRUE),
    (5, 'You have a new friend suggestion.', FALSE)
) AS sample(user_id, message, is_read)
WHERE NOT EXISTS (
    SELECT 1
    FROM public.notifications AS existing
    WHERE existing.user_id = sample.user_id
      AND existing.message = sample.message
);
INSERT INTO public.dismissed (user_id, dismissed_id) VALUES
    (1, 5)
ON CONFLICT DO NOTHING;

-- 1. Show every user.
SELECT id, name
FROM public.users
ORDER BY id;

-- 2. Find one user by ID.
SELECT id, name
FROM public.users
WHERE id = 1;

-- 3. Show all friendship pairs with both users' names.
SELECT a.name AS user_1, b.name AS user_2
FROM public.friendships AS f
JOIN public.users AS a ON a.id = f.user_id_1
JOIN public.users AS b ON b.id = f.user_id_2
ORDER BY a.id, b.id;

-- 4. Count users and friendship pairs.
SELECT
    (SELECT COUNT(*) FROM public.users) AS user_count,
    (SELECT COUNT(*) FROM public.friendships) AS friendship_count;

-- 5. Find recommendations for user 1 (Abel), ranked by mutual friends.
WITH user_friends AS (
    SELECT CASE WHEN user_id_1 = 1 THEN user_id_2 ELSE user_id_1 END AS friend_id
    FROM public.friendships
    WHERE user_id_1 = 1 OR user_id_2 = 1
), candidate_edges AS (
    SELECT
        uf.friend_id AS mutual_friend_id,
        CASE
            WHEN f.user_id_1 = uf.friend_id THEN f.user_id_2
            ELSE f.user_id_1
        END AS candidate_id
    FROM user_friends AS uf
    JOIN public.friendships AS f
      ON f.user_id_1 = uf.friend_id OR f.user_id_2 = uf.friend_id
)
SELECT u.id, u.name, COUNT(*) AS mutual_friend_count
FROM candidate_edges AS ce
JOIN public.users AS u ON u.id = ce.candidate_id
WHERE ce.candidate_id <> 1
  AND NOT EXISTS (
      SELECT 1 FROM public.friendships AS existing
      WHERE (existing.user_id_1 = 1 AND existing.user_id_2 = ce.candidate_id)
         OR (existing.user_id_1 = ce.candidate_id AND existing.user_id_2 = 1)
  )
GROUP BY u.id, u.name
ORDER BY mutual_friend_count DESC, u.name ASC;


-- CRUD examples (run individually; replace example values as needed).
-- INSERT a user:
-- INSERT INTO public.users (id, name) VALUES (6, 'Nahom Kebede');
--
-- READ one user:
-- SELECT id, name FROM public.users WHERE id = 6;
--
-- UPDATE a user:
-- UPDATE public.users SET name = 'Nahom K.' WHERE id = 6;
--
-- DELETE a user (their friendship rows cascade automatically):
-- DELETE FROM public.users WHERE id = 6;
--
-- INSERT a friendship (always store the smaller ID first):
-- INSERT INTO public.friendships (user_id_1, user_id_2) VALUES (1, 5);
--
-- DELETE a friendship:
-- DELETE FROM public.friendships WHERE user_id_1 = 1 AND user_id_2 = 5;


-- Scalable menu queries (use LIMIT/OFFSET for terminal pagination).
-- Browse one page of users:
-- SELECT id, name FROM public.users ORDER BY id LIMIT 20 OFFSET 0;
--
-- Search names by prefix (case-insensitive; uses users_name_lower_prefix_idx):
-- SELECT id, name FROM public.users
-- WHERE lower(name) LIKE lower('ab%') ORDER BY lower(name), id LIMIT 20 OFFSET 0;
--
-- Total network counts:
-- SELECT (SELECT COUNT(*) FROM public.users) AS users,
--        (SELECT COUNT(*) FROM public.friendships) AS friendships;
--
-- Average friends per user (each undirected edge contributes two degrees):
-- SELECT COALESCE(2.0 * COUNT(f.*) / NULLIF((SELECT COUNT(*) FROM public.users), 0), 0)
-- FROM public.friendships f;


-- A user's friends (two index lookups; faster than "user_id_1 = x OR user_id_2 = x"):
-- SELECT u.id, u.name
-- FROM (SELECT user_id_2 AS id FROM public.friendships WHERE user_id_1 = 1
--       UNION ALL
--       SELECT user_id_1 AS id FROM public.friendships WHERE user_id_2 = 1) AS fr
-- JOIN public.users u ON u.id = fr.id
-- ORDER BY u.id;
--
-- Users with no friendships:
-- SELECT u.id, u.name FROM public.users u
-- WHERE NOT EXISTS (SELECT 1 FROM public.friendships f WHERE f.user_id_1 = u.id)
--   AND NOT EXISTS (SELECT 1 FROM public.friendships f WHERE f.user_id_2 = u.id)
-- ORDER BY u.id;

-- 6. Show incoming friend requests for user 5.
SELECT fr.id, sender.id AS from_id, sender.name AS from_name,
       recipient.id AS to_id, recipient.name AS to_name,
       fr.status, fr.created_at
FROM public.friend_requests AS fr
JOIN public.users AS sender ON sender.id = fr.from_id
JOIN public.users AS recipient ON recipient.id = fr.to_id
WHERE fr.to_id = 5
ORDER BY fr.created_at DESC, fr.id DESC;

-- 7. Show unread notifications for user 1.
SELECT id, message, created_at
FROM public.notifications
WHERE user_id = 1 AND "read" = FALSE
ORDER BY created_at DESC, id DESC;

-- CRUD examples (run individually; replace example values as needed).
-- Send a friend request:
-- INSERT INTO public.friend_requests (from_id, to_id) VALUES (1, 4);
-- Accept a request:
-- UPDATE public.friend_requests SET status = 'accepted'
-- WHERE id = 1 AND to_id = 5 AND status = 'pending';
-- Decline a request:
-- UPDATE public.friend_requests SET status = 'declined'
-- WHERE id = 1 AND to_id = 5 AND status = 'pending';
-- Create a notification:
-- INSERT INTO public.notifications (user_id, message) VALUES (1, 'You have a new update.');
-- Mark a notification as read:
-- UPDATE public.notifications SET "read" = TRUE WHERE id = 1 AND user_id = 1;


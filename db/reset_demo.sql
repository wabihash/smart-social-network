-- WARNING: Presentation reset only. This permanently deletes demo-related rows
-- and users above ID 8. Do not run against a database containing real data.
TRUNCATE public.friend_requests, public.notifications, public.dismissed, public.friendships RESTART IDENTITY;
DELETE FROM public.users WHERE id > 8;
UPDATE public.users SET bio = NULL, photo = NULL, photo_type = NULL;

-- Repeatable demo dataset. All demo accounts share a separately provided password.
INSERT INTO public.users (id, name) VALUES
    (1, 'Abel Tadesse'), (2, 'Ruth Kebede'), (3, 'Liya Daniel'),
    (4, 'Selam Bekele'), (5, 'Dawit Alemu'), (6, 'Abenet Kassa'),
    (7, 'Abigail Mekonnen'), (8, 'Abraham Desta')
ON CONFLICT (id) DO NOTHING;

UPDATE public.users SET email = CASE id
    WHEN 1 THEN 'abel@example.com' WHEN 2 THEN 'ruth@example.com'
    WHEN 3 THEN 'liya@example.com' WHEN 4 THEN 'selam@example.com'
    WHEN 5 THEN 'dawit@example.com' WHEN 6 THEN 'abenet@example.com'
    WHEN 7 THEN 'abigail@example.com' WHEN 8 THEN 'abraham@example.com' END
WHERE id BETWEEN 1 AND 8;

UPDATE public.users SET password_hash = CASE id
    WHEN 1 THEN 'pbkdf2_sha256$600000$/oNYJTzrgB8aECeJRokCWg==$9kkV/joCakS6ZNKJJAP5754V/vbJpWn8UTm3gOJXESI='
    WHEN 2 THEN 'pbkdf2_sha256$600000$R0U7gHoBsFpfwIcZvgUvmA==$7ToppdVVBZm0tWxBjTWG4M8/S/s/piGHVN0/+N3L3M0='
    WHEN 3 THEN 'pbkdf2_sha256$600000$UN2p4IAbibrhNlO28AcH4w==$qS+egz9Oz6wNRGLOGtakWrFydxRjU61vyx1YTwUa62Y='
    WHEN 4 THEN 'pbkdf2_sha256$600000$f53bD5xCm7Tvsnc0F9KQLw==$l2nkpmud449liIL2EBAXmbfrMP5hyTRlnGLV0EdTXCo='
    WHEN 5 THEN 'pbkdf2_sha256$600000$C8KivLPCHEq4FECT3VCiJQ==$RSXgZlxjYf24/OQrgs5CvSSxsJLuWb3UtsKtpbJ/VfQ='
    WHEN 6 THEN 'pbkdf2_sha256$600000$urdoyuvUHvQyHyp/M2a7cQ==$QDBmlYntTmuADPUEuxL1ZFn1MvlDBH4m4PNHs9Q5AnQ='
    WHEN 7 THEN 'pbkdf2_sha256$600000$wereBaSeDYbSR3wZogIFLA==$ov3xDX0Vm2ub5YY3lTUaWK5R7JBKTN/DBZUl5EMqQ9g='
    WHEN 8 THEN 'pbkdf2_sha256$600000$XHHCNZ03uSb/fjm4hJZQ4w==$I/ImZvdDKiM8/Qy29Ads7pAyoifo4wzzGRR0602rmTM='
END WHERE id BETWEEN 1 AND 8;

INSERT INTO public.friendships (user_id_1, user_id_2) VALUES
    (1,2), (1,3), (2,4), (3,4), (2,5)
ON CONFLICT (user_id_1, user_id_2) DO NOTHING;

DELETE FROM public.dismissed WHERE user_id = 1 AND dismissed_id = 5;
DELETE FROM public.friend_requests WHERE from_id = 1 AND to_id = 5 AND status = 'pending';
DELETE FROM public.notifications WHERE user_id = 1 AND message = 'Ruth sent you a friend request.';

INSERT INTO public.friend_requests (from_id, to_id, status) VALUES
    (3,5,'accepted'), (4,1,'declined'), (6,1,'pending'), (7,1,'pending')
ON CONFLICT DO NOTHING;

UPDATE public.notifications SET actor_id = 3
WHERE user_id = 1 AND message = 'Liya accepted your friend request.';
INSERT INTO public.notifications (user_id, message, "read", actor_id)
SELECT s.user_id, s.message, s.is_read, s.actor_id FROM (VALUES
    (1, 'Liya accepted your friend request.', TRUE, 3),
    (5, 'You have a new friend suggestion.', FALSE, NULL::integer),
    (1, 'Abenet Kassa sent you a friend request.', FALSE, 6),
    (1, 'Abigail Mekonnen sent you a friend request.', FALSE, 7)
) AS s(user_id, message, is_read, actor_id)
WHERE NOT EXISTS (SELECT 1 FROM public.notifications n WHERE n.user_id=s.user_id AND n.message=s.message);
SELECT setval(pg_get_serial_sequence('public.users','id'), GREATEST((SELECT COALESCE(MAX(id),0) FROM public.users), 1));

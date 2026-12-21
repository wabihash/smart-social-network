import React, { useState } from 'react';
import { sendFriendRequest } from '../api.js';
import Avatar from './Avatar.jsx';

// One person in a list: avatar, name, a line under it, and an action on the right.
export default function PersonRow({ person, subtitle, href, action, name }) {
  const body = (
    <>
      <Avatar person={person} size={46} />
      <span className="ss-person-text">
        <strong>{name || person.name}</strong>
        {subtitle && <small>{subtitle}</small>}
      </span>
    </>
  );
  return (
    <div className="ss-person-row">
      {href ? <a className="ss-person-main" href={href}>{body}</a> : <span className="ss-person-main">{body}</span>}
      {action && <span className="ss-person-action">{action}</span>}
    </div>
  );
}

// "Add" sends a friend request and turns into a disabled "Requested".
export function AddButton({ userId, personId, requested = false, onSent, big = false, label = 'Add' }) {
  const [sent, setSent] = useState(requested);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function send() {
    setBusy(true);
    setError('');
    try {
      await sendFriendRequest(userId, personId);
      setSent(true);
      onSent?.(personId);
    } catch (err) {
      if (err.status === 409 && /pending/i.test(err.message)) { setSent(true); onSent?.(personId); }
      else setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  const cls = big ? 'ss-button ss-button-primary' : 'ss-pill ss-pill-solid';
  if (sent || requested) return <button className={`${cls} ss-requested`} disabled>Requested</button>;
  return (
    <>
      <button className={cls} onClick={send} disabled={busy} title={error || undefined}>{busy ? '…' : label}</button>
      {error && big && <span className="ss-inline-error">{error}</span>}
    </>
  );
}

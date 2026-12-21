import React, { useEffect, useState } from 'react';
import { markAllRead, notifications } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import Icon from '../components/Icons.jsx';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import { isToday, timeLabel } from '../lib/helpers.js';

function Item({ item }) {
  return (
    <div className={`ss-note-item ${item.read ? '' : 'unread'}`}>
      {item.actor ? <Avatar person={item.actor} size={44} /> : <span className="ss-note-icon"><Icon name="people" size={22} /></span>}
      <span className="ss-note-text">{item.message}<small>{timeLabel(item.created_at)}</small></span>
      {!item.read && <span className="ss-dot" aria-label="Unread" />}
    </div>
  );
}

// Screen 11: notifications, grouped into Today and Earlier.
export default function NotificationsScreen({ user }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => { notifications(user.id).then(setData).catch(err => setError(err.message)); }, [user.id]);

  async function readAll() {
    setError('');
    try {
      await markAllRead(user.id);
      setData({ unread: 0, items: data.items.map(item => ({ ...item, read: true })) });
    } catch (err) {
      setError(err.message);
    }
  }

  const today = (data?.items || []).filter(item => isToday(item.created_at));
  const earlier = (data?.items || []).filter(item => !isToday(item.created_at));
  return (
    <>
      <BackHeader title="Notifications" back="15"
        action={data && data.unread > 0 ? <button className="ss-link-button ss-green" onClick={readAll}>Mark all read</button> : null} />
      <Message>{error}</Message>
      {!data && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {data && data.items.length === 0 && <EmptyState icon="bell" title="You’re all caught up">We’ll tell you here when someone adds you or accepts your request.</EmptyState>}
      {today.length > 0 && <><h2 className="ss-section-title">Today</h2><div className="ss-card ss-list">{today.map(item => <Item key={item.id} item={item} />)}</div></>}
      {earlier.length > 0 && <><h2 className="ss-section-title">Earlier</h2><div className="ss-card ss-list">{earlier.map(item => <Item key={item.id} item={item} />)}</div></>}
    </>
  );
}

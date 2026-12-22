import React, { useEffect, useState } from 'react';
import { friends as loadFriends, notifications as loadNotifications, suggestions as loadSuggestions } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import Icon from '../components/Icons.jsx';
import { EmptyState, Message } from '../components/Layout.jsx';
import PersonRow, { AddButton } from '../components/PersonRow.jsx';
import { firstName, mutualText } from '../lib/helpers.js';

// Screen 04: Home.
export default function HomeScreen({ user, photoVersion }) {
  const [friendList, setFriendList] = useState(null);
  const [people, setPeople] = useState(null);
  const [unread, setUnread] = useState(0);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([loadFriends(user.id), loadSuggestions(user.id, 20)])
      .then(([f, s]) => { setFriendList(f.items); setPeople(s.items); })
      .catch(err => setError(err.message));
    loadNotifications(user.id).then(n => setUnread(n.unread)).catch(() => {});
  }, [user.id]);

  const loading = friendList === null && !error;
  const empty = friendList && friendList.length === 0 && people && people.length === 0;

  return (
    <div className="ss-home">
      <header className="ss-home-header ss-home-banner">
        <svg className="ss-banner-art" viewBox="0 0 360 200" aria-hidden="true">
          <line x1="120" y1="60" x2="220" y2="110" /><line x1="220" y1="110" x2="320" y2="50" />
          <line x1="220" y1="110" x2="280" y2="170" /><line x1="120" y1="60" x2="60" y2="150" />
          <circle cx="120" cy="60" r="9" /><circle cx="320" cy="50" r="9" /><circle cx="280" cy="170" r="9" />
          <circle cx="60" cy="150" r="9" /><circle cx="220" cy="110" r="15" className="me" />
        </svg>
        <div className="ss-banner-text">
          <small>Welcome back,</small>
          <h1>{firstName(user.name)}</h1>
          <div className="ss-banner-stats">
            <a href="#09"><strong>{friendList ? friendList.length : '–'}</strong><span>{friendList && friendList.length === 1 ? 'friend' : 'friends'}</span></a>
            <a href="#05"><strong>{people ? (people.length >= 20 ? '20+' : people.length) : '–'}</strong><span>people you may know</span></a>
            <a href="#11" className={unread > 0 ? 'ss-stat-new' : ''}><strong>{unread}</strong><span>new {unread === 1 ? 'notification' : 'notifications'}</span></a>
          </div>
        </div>
        <div className="ss-banner-actions">
          <a className={`ss-icon-button ss-bell ${unread > 0 ? 'ss-bell-new' : ''}`} href="#11"
            aria-label={unread > 0 ? `Notifications, ${unread} unread` : 'Notifications'}>
            <Icon name="bell" />{unread > 0 && <span className="ss-badge">{unread > 9 ? '9+' : unread}</span>}
          </a>
          <a href="#15" aria-label="Profile and settings"><Avatar person={user} me size={44} version={photoVersion} /></a>
        </div>
      </header>

      <a className="ss-search-link" href="#06"><Icon name="search" size={20} /> Search people by name</a>
      <Message>{error}</Message>
      {loading && <p className="ss-muted ss-loading">Loading…</p>}

      {empty && (
        <EmptyState icon="people" title="Welcome! Let’s find your friends"
          action={<a className="ss-pill ss-pill-solid" href="#06">Search people</a>}>
          Search for someone you know. Once you have friends, we suggest people you may know.
        </EmptyState>
      )}

      {friendList && friendList.length > 0 && (
        <>
          <div className="ss-section-head"><h2>Friends</h2><a href="#09">See all</a></div>
          <div className="ss-friend-strip">
            {friendList.map(friend => (
              <a key={friend.id} href="#09" className="ss-friend-chip">
                <Avatar person={friend} size={54} />
                <span>{firstName(friend.name)}</span>
              </a>
            ))}
          </div>
        </>
      )}

      {people && people.length > 0 && (
        <>
          <div className="ss-section-head"><h2>People you may know</h2><a href="#05">See all</a></div>
          <div className="ss-card ss-list">
            {people.slice(0, 3).map(person => (
              <PersonRow key={person.id} person={person} href={`#07/${person.id}`} subtitle={mutualText(person.mutual)}
                action={<AddButton userId={user.id} personId={person.id} requested={person.requested} />} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}

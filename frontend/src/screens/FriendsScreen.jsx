import React, { useEffect, useState } from 'react';
import { addFriend, friends as loadFriends, removeFriend, search } from '../api.js';
import Icon from '../components/Icons.jsx';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import PersonRow from '../components/PersonRow.jsx';
import { mutualText } from '../lib/helpers.js';

// Screen 09: my friends, with a filter box, Remove in a "..." menu, and Add
// for people found by search when no friend matches.
export default function FriendsScreen({ user }) {
  const [items, setItems] = useState(null);
  const [query, setQuery] = useState('');
  const [others, setOthers] = useState([]);
  const [menuFor, setMenuFor] = useState(null);
  const [error, setError] = useState('');

  const load = () => loadFriends(user.id).then(r => setItems(r.items)).catch(err => setError(err.message));
  useEffect(() => { load(); }, [user.id]);

  const text = query.trim().toLowerCase();
  const shown = (items || []).filter(friend => friend.name.toLowerCase().includes(text));

  useEffect(() => {
    if (!text || shown.length > 0) { setOthers([]); return; }
    let live = true;
    search(query.trim(), user.id)
      .then(r => live && setOthers(r.items.filter(item => item.relation === 'none')))
      .catch(() => live && setOthers([]));
    return () => { live = false; };
  }, [text, shown.length, user.id]);

  async function add(person) {
    setError('');
    try { await addFriend(user.id, person.id); setQuery(''); await load(); } catch (err) { setError(err.message); }
  }
  async function remove(person) {
    setMenuFor(null);
    setError('');
    try { await removeFriend(user.id, person.id); setItems(items.filter(item => item.id !== person.id)); } catch (err) { setError(err.message); }
  }

  return (
    <>
      <BackHeader title="My friends" back="15" action={items && <span className="ss-muted ss-small">{items.length} {items.length === 1 ? 'friend' : 'friends'}</span>} />
      <label className="ss-search-box">
        <Icon name="search" size={20} />
        <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Find in your friends" aria-label="Find in your friends" />
      </label>
      <Message>{error}</Message>
      {items === null && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {items && items.length === 0 && !text && (
        <EmptyState icon="user" title="No friends yet">Type a name above to find someone you know.</EmptyState>
      )}
      {shown.length > 0 && (
        <div className="ss-card ss-list">
          {shown.map(friend => (
            <PersonRow key={friend.id} person={friend} subtitle={mutualText(friend.mutual)} action={
              <span className="ss-menu-wrap">
                <button className="ss-x" aria-label={`More for ${friend.name}`} onClick={() => setMenuFor(menuFor === friend.id ? null : friend.id)}>…</button>
                {menuFor === friend.id && <button className="ss-popup" onClick={() => remove(friend)}>Remove</button>}
              </span>} />
          ))}
        </div>
      )}
      {text && shown.length === 0 && (
        <>
          {others.length > 0 && <p className="ss-count-line">None of your friends is called ‘{query.trim()}’. People in the network:</p>}
          {others.length === 0 ? (
            <EmptyState icon="search" title={`No one named ‘${query.trim()}’`}>
              They may not have joined yet. Check the spelling or try fewer letters.
            </EmptyState>
          ) : (
            <div className="ss-card ss-list">
              {others.map(person => (
                <PersonRow key={person.id} person={person} subtitle={mutualText(person.mutual)}
                  action={<button className="ss-pill ss-pill-solid" onClick={() => add(person)}>Add</button>} />
              ))}
            </div>
          )}
        </>
      )}
    </>
  );
}

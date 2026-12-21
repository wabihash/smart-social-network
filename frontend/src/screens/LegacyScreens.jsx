// Screens 04, 05, 09, 10 and 11 from the first prototype. They still use the
// sample data in data.js and are rebuilt on the live API in phases 7 to 9.
import React, { useEffect, useMemo, useState } from 'react';
import { currentUser, incomingRequests, initialNotifications, people, recommendationsFor } from '../data.js';
import { addFriend as addFriendRequest, getNetwork, removeFriend as removeFriendRequest } from '../api.js';

function Avatar({ person, size = '' }) {
  return <span className={`avatar ${size}`} aria-label={person.name}>{person.initials}</span>;
}

function Button({ children, variant = 'primary', ...props }) {
  return <button className={`button ${variant}`} {...props}>{children}</button>;
}

function PersonCard({ person, action, rank }) {
  return (
    <article className="person-card">
      {rank !== undefined && <span className="rank-number">{String(rank).padStart(2, '0')}</span>}
      <div className="person-summary">
        <Avatar person={person} />
        <span className="person-copy"><strong>{person.name}</strong><span>{person.role}</span>
          <small>{person.mutual} mutual {person.mutual === 1 ? 'friend' : 'friends'}</small>
        </span>
      </div>
      {action}
    </article>
  );
}

function SuggestionActions({ person, sentRequests, onSendRequest, onDismiss }) {
  return <div className="suggestion-actions"><Button disabled={sentRequests.includes(person.id)} onClick={() => onSendRequest(person.id)}>{sentRequests.includes(person.id) ? 'Request sent' : '+ Add friend'}</Button><Button variant="outline" aria-label={`Dismiss ${person.name}`} onClick={() => onDismiss(person.id)}>Dismiss</Button></div>;
}

function SuggestionsScreen({ ranked, friends, networkPeople, sentRequests, dismissed, onSendRequest, onDismiss }) {
  const suggestions = useMemo(() => recommendationsFor(currentUser.id, [...sentRequests, ...dismissed], friends, networkPeople), [friends, networkPeople, sentRequests, dismissed]);
  return <><div className="page-heading"><span className="eyebrow">YOUR NEXT HELLO</span><h1>{ranked ? 'Ranked suggestions' : 'People you may know'}</h1><p>{ranked ? 'Recommendations are ordered by the number of mutual friends.' : 'Meet people already connected to your circle.'}</p></div>
    {ranked ? <div className="discover-list ranked-list">{suggestions.map((person, index) => <PersonCard key={person.id} person={person} rank={index + 1} action={<SuggestionActions person={person} sentRequests={sentRequests} onSendRequest={onSendRequest} onDismiss={onDismiss} />} />)}{!suggestions.length && <EmptySuggestions />}</div> : <div className="suggestion-grid full-suggestions">{suggestions.map(person => <article className="suggestion-card" key={person.id}><div className="suggestion-person"><Avatar person={person} size="large" /><strong>{person.name}</strong><span>{person.role}</span><small>{person.mutual} mutual {person.mutual === 1 ? 'friend' : 'friends'}</small></div><SuggestionActions person={person} sentRequests={sentRequests} onSendRequest={onSendRequest} onDismiss={onDismiss} /></article>)}{!suggestions.length && <EmptySuggestions />}</div>}
  </>;
}

function EmptySuggestions() {
  return <div className="empty-state"><span>OK</span><h3>You are all caught up</h3><p>New suggestions will appear here.</p></div>;
}

function FriendsScreen({ friends, peopleInNetwork, onAddFriend, onRemoveFriend }) {
  const [query, setQuery] = useState('');
  const friendsSet = new Set(friends);
  const available = peopleInNetwork.filter(person => person.id !== currentUser.id && !friendsSet.has(person.id) && person.name.toLowerCase().includes(query.trim().toLowerCase()));
  const friendPeople = friends.map(id => peopleInNetwork.find(person => person.id === id)).filter(Boolean);
  return <><div className="page-heading"><span className="eyebrow">YOUR CIRCLE</span><h1>My friends</h1><p>Add someone you know, or remove a connection from your list.</p></div>
    <div className="stat-strip"><div><strong>{friends.length}</strong><span>Friends</span></div><div><strong>{friendPeople.filter(person => person.city === currentUser.city).length}</strong><span>In your city</span></div><div><strong>{incomingRequests.length}</strong><span>New requests</span></div></div>
    <div className="section-heading"><div><span className="eyebrow">ADD A FRIEND</span><h2>Find someone in the network</h2></div></div>
    <label className="search-box friend-search"><span>Find</span><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Type a name" aria-label="Find a friend to add" /></label>
    <div className="discover-list friend-add-list">{available.slice(0, 3).map(person => <PersonCard key={person.id} person={person} action={<Button onClick={() => onAddFriend(person.id)}>Add friend</Button>} />)}</div>
    <div className="section-heading friends-list-heading"><div><span className="eyebrow">ALL CONNECTIONS</span><h2>People you know</h2></div></div>
    <div className="discover-list">{friendPeople.map(person => <PersonCard key={person.id} person={person} action={<Button variant="outline" onClick={() => onRemoveFriend(person.id)}>Remove</Button>} />)}{!friendPeople.length && <EmptySuggestions />}</div>
  </>;
}

function RequestsScreen({ friends, setFriends, sentRequests, setSentRequests }) {
  const [removed, setRemoved] = useState([]);
  const [tab, setTab] = useState('received');
  const requests = incomingRequests.filter(request => !removed.includes(request.id));
  const sent = people.filter(person => sentRequests.includes(person.id));
  return <><div className="page-heading"><span className="eyebrow">GOOD THINGS START HERE</span><h1>Friend requests</h1><p>Say hello to someone new in your circle.</p></div>
    <div className="request-tabs"><button className={tab === 'received' ? 'selected' : ''} onClick={() => setTab('received')}>Received <span>{requests.length}</span></button><button className={tab === 'sent' ? 'selected' : ''} onClick={() => setTab('sent')}>Sent <span>{sent.length}</span></button></div>
    <div className="discover-list">{tab === 'received' ? requests.map(request => { const person = people.find(candidate => candidate.id === request.id); return <article className="request-card" key={request.id}><div className="person-summary"><Avatar person={person} /><span className="person-copy"><strong>{person.name}</strong><span>{person.role}</span><small>{request.note}</small></span></div><div className="request-actions"><Button onClick={() => { if (!friends.includes(person.id)) setFriends([...friends, person.id]); setRemoved([...removed, request.id]); }}>Accept</Button><Button variant="outline" onClick={() => setRemoved([...removed, request.id])}>Decline</Button></div></article>; }) : sent.map(person => <PersonCard key={person.id} person={person} action={<Button variant="outline" onClick={() => setSentRequests(sentRequests.filter(id => id !== person.id))}>Cancel</Button>} />)}{!(tab === 'received' ? requests.length : sent.length) && <EmptySuggestions />}</div>
  </>;
}

function NotificationsScreen() {
  const [items, setItems] = useState(initialNotifications);
  function markRead() { setItems(items.map(item => ({ ...item, unread: false }))); }
  return <><div className="page-heading notification-heading"><div><span className="eyebrow">YOUR LATEST UPDATES</span><h1>Notifications</h1><p>Small moments from your growing circle.</p></div><button className="text-link" onClick={markRead}>Mark all as read</button></div><div className="notification-list">{items.map(item => { const person = people.find(candidate => candidate.id === item.personId); return <article className={`notification-item ${item.unread ? 'unread' : ''}`} key={item.id}><Avatar person={person} /><p><strong>{person.name}</strong> {item.text}<small>{item.time}</small></p>{item.unread && <span className="unread-dot" aria-label="Unread" />}</article>; })}</div><div className="notification-note"><span>*</span><p>That is everything for now.<br /><small>We will let you know when something new happens.</small></p></div></>;
}

export default function LegacyScreens({ screen }) {
  const [friends, setFriends] = useState(currentUser.friends);
  const [networkPeople, setNetworkPeople] = useState(people);
  const [networkError, setNetworkError] = useState('');
  const [sentRequests, setSentRequests] = useState([]);
  const [dismissed, setDismissed] = useState([]);
  async function refreshNetwork() {
    try {
      const result = await getNetwork(currentUser.id);
      const adjacency = new Map((result.nodes || []).map(node => [node.id, []]));
      for (const edge of result.edges || []) {
        if (adjacency.has(edge.a) && adjacency.has(edge.b)) {
          adjacency.get(edge.a).push(edge.b);
          adjacency.get(edge.b).push(edge.a);
        }
      }
      const mappedPeople = (result.nodes || []).map(node => {
        const sample = people.find(person => person.id === node.id);
        return {
          ...sample,
          id: node.id,
          name: node.name,
          initials: node.name.split(/\s+/).map(part => part[0]).join('').slice(0, 2).toUpperCase(),
          role: sample?.role || 'Network member',
          city: sample?.city || '',
          friends: adjacency.get(node.id) || [],
        };
      });
      setNetworkPeople(mappedPeople);
      setFriends(adjacency.get(currentUser.id) || []);
      setNetworkError('');
    } catch (error) {
      setNetworkError(`Could not load live network data: ${error.message}`);
    }
  }
  useEffect(() => { refreshNetwork(); }, []);
  function sendRequest(id) { if (!sentRequests.includes(id)) setSentRequests([...sentRequests, id]); }
  function dismissSuggestion(id) { if (!dismissed.includes(id)) setDismissed([...dismissed, id]); }
  async function addFriend(id) {
    try {
      await addFriendRequest(currentUser.id, id);
      await refreshNetwork();
    } catch (error) {
      setNetworkError(`Could not add friend: ${error.message}`);
    }
  }
  async function removeFriend(id) {
    try {
      await removeFriendRequest(currentUser.id, id);
      await refreshNetwork();
    } catch (error) {
      setNetworkError(`Could not remove friend: ${error.message}`);
    }
  }
  let content = null;
  if (screen === '04') content = <SuggestionsScreen friends={friends} networkPeople={networkPeople} sentRequests={sentRequests} dismissed={dismissed} onSendRequest={sendRequest} onDismiss={dismissSuggestion} />;
  if (screen === '05') content = <SuggestionsScreen ranked friends={friends} networkPeople={networkPeople} sentRequests={sentRequests} dismissed={dismissed} onSendRequest={sendRequest} onDismiss={dismissSuggestion} />;
  if (screen === '09') content = <FriendsScreen friends={friends} peopleInNetwork={networkPeople} onAddFriend={addFriend} onRemoveFriend={removeFriend} />;
  if (screen === '10') content = <RequestsScreen friends={friends} setFriends={setFriends} sentRequests={sentRequests} setSentRequests={setSentRequests} />;
  if (screen === '11') content = <NotificationsScreen />;
  return <div className="ss-legacy">{networkError && <p role="alert" className="api-warning">{networkError}</p>}{content}</div>;
}

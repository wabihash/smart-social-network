import React, { useEffect, useMemo, useState } from 'react';
import { currentUser, incomingRequests, initialNotifications, people, recommendationsFor } from './data.js';
import { addFriend as addFriendRequest, getNetwork, removeFriend as removeFriendRequest } from './api.js';
import SearchScreen from './screens/SearchScreen';
import WhySuggestedScreen from './screens/WhySuggestedScreen';
import DismissedScreen from './screens/DismissedScreen';
import ProfileScreen from './screens/ProfileScreen';
import NetworkScreen from './screens/NetworkScreen';
import CleaningReportScreen from './screens/CleaningReportScreen';

const screens = [
  { id: '01', name: 'Welcome', public: true },
  { id: '02', name: 'Sign up', public: true },
  { id: '03', name: 'Log in', public: true },
  { id: '04', name: 'Suggestions' },
  { id: '05', name: 'Ranked suggestions' },
  { id: '06', name: 'Search' },
  { id: '07', name: 'Why suggested' },
  { id: '09', name: 'Friends' },
  { id: '10', name: 'Requests' },
  { id: '11', name: 'Notifications' },
  { id: '12', name: 'My network' },
  { id: '13', name: 'Dismissed' },
  { id: '14', name: 'Profile' },
  { id: '16', name: 'Cleaning report' },
];

function Avatar({ person, size = '' }) {
  return <span className={`avatar ${size}`} aria-label={person.name}>{person.initials}</span>;
}

function Brand({ onHome }) {
  return <button className="brand" onClick={onHome} aria-label="Smart Social home"><span className="brand-mark">s</span><span>smart<span className="brand-light">social</span></span></button>;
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

function AuthScreen({ mode, onMode, onDone }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const isSignup = mode === '02';
  function submit(event) {
    event.preventDefault();
    onDone();
  }
  return (
    <main className="auth-layout">
      <section className="auth-art">
        <Brand onHome={onDone} />
        <div className="auth-message"><span className="eyebrow light">A little closer, every day</span><h1>Good people.<br />Great connections.</h1><p>Meet the friends you have not met yet.</p></div>
        <div className="auth-orbit orbit-one"><Avatar person={people[3]} /></div><div className="auth-orbit orbit-two"><Avatar person={people[1]} /></div><div className="auth-orbit orbit-three"><Avatar person={people[2]} /></div>
        <span className="auth-caption">Your people are already connected.</span>
      </section>
      <section className="auth-panel">
        <div className="auth-form-wrap"><div className="mobile-brand"><Brand onHome={onDone} /></div>
          <span className="eyebrow">{isSignup ? 'JOIN YOUR CIRCLE' : 'WELCOME BACK'}</span>
          <h2>{isSignup ? 'Create your account' : 'Good to see you again'}</h2>
          <p className="muted">{isSignup ? 'Start finding the people who make life richer.' : 'Your friends are just around the corner.'}</p>
          <form onSubmit={submit} className="form-stack">
            {isSignup && <label>Full name<input required autoComplete="name" value={name} onChange={event => setName(event.target.value)} placeholder="Your name" /></label>}
            <label>Email address<input required type="email" autoComplete="email" value={email} onChange={event => setEmail(event.target.value)} placeholder="you@example.com" /></label>
            <label>Password<input required minLength="8" type="password" autoComplete={isSignup ? 'new-password' : 'current-password'} value={password} onChange={event => setPassword(event.target.value)} placeholder="At least 8 characters" /></label>
            {!isSignup && <button type="button" className="text-link forgot">Forgot password?</button>}
            <Button type="submit">{isSignup ? 'Create account' : 'Log in'} <span aria-hidden="true">-&gt;</span></Button>
          </form>
          <p className="auth-switch">{isSignup ? 'Already have an account?' : 'New to Smart Social?'} <button className="text-link" onClick={() => onMode(isSignup ? '03' : '02')}>{isSignup ? 'Log in' : 'Create an account'}</button></p>
          <p className="legal">By continuing, you agree to our <a href="#terms">Terms</a> and <a href="#privacy">Privacy Policy</a>.</p>
        </div>
      </section>
    </main>
  );
}

function WelcomeScreen({ onNavigate }) {
  return <main className="auth-layout">
    <section className="auth-art"><Brand onHome={() => onNavigate('01')} /><div className="auth-message"><span className="eyebrow light">A little closer, every day</span><h1>Good people.<br />Great connections.</h1><p>Meet the friends you have not met yet.</p></div><div className="auth-orbit orbit-one"><Avatar person={people[3]} /></div><div className="auth-orbit orbit-two"><Avatar person={people[1]} /></div><div className="auth-orbit orbit-three"><Avatar person={people[2]} /></div><span className="auth-caption">Your people are already connected.</span></section>
    <section className="auth-panel"><div className="auth-form-wrap"><div className="mobile-brand"><Brand onHome={() => onNavigate('01')} /></div><span className="eyebrow">FIND YOUR PEOPLE</span><h2>Welcome to Smart Social</h2><p className="muted">Good connections are closer than you think.</p><div className="form-stack"><Button onClick={() => onNavigate('02')}>Create an account -&gt;</Button><Button variant="outline" onClick={() => onNavigate('03')}>Log in</Button></div><p className="legal">A thoughtful place to grow your circle.</p></div></section>
  </main>;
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

export default function App() {
  const [screen, setScreen] = useState('01');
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
  function navigate(id) { setScreen(id); }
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
  function renderScreen() {
    if (screen === '01') return <WelcomeScreen onNavigate={navigate} />;
    if (screen === '02' || screen === '03') return <AuthScreen mode={screen} onMode={navigate} onDone={() => navigate('04')} />;
    if (screen === '04') return <SuggestionsScreen friends={friends} networkPeople={networkPeople} sentRequests={sentRequests} dismissed={dismissed} onSendRequest={sendRequest} onDismiss={dismissSuggestion} />;
    if (screen === '05') return <SuggestionsScreen ranked friends={friends} networkPeople={networkPeople} sentRequests={sentRequests} dismissed={dismissed} onSendRequest={sendRequest} onDismiss={dismissSuggestion} />;
    if (screen === '06') return <SearchScreen />;
    if (screen === '07') return <WhySuggestedScreen />;
    if (screen === '09') return <FriendsScreen friends={friends} peopleInNetwork={networkPeople} onAddFriend={addFriend} onRemoveFriend={removeFriend} />;
    if (screen === '10') return <RequestsScreen friends={friends} setFriends={setFriends} sentRequests={sentRequests} setSentRequests={setSentRequests} />;
    if (screen === '11') return <NotificationsScreen />;
    if (screen === '12') return <NetworkScreen />;
    if (screen === '13') return <DismissedScreen />;
    if (screen === '14') return <ProfileScreen />;
    if (screen === '16') return <CleaningReportScreen />;
    return null;
  }
  const isAuth = ['01', '02', '03'].includes(screen);
  return isAuth ? <div className="auth-shell">{renderScreen()}<div className="screen-switcher"><span>Prototype screens</span>{screens.map(item => <button className={screen === item.id ? 'active' : ''} key={item.id} onClick={() => navigate(item.id)}>{item.id} {item.name}</button>)}</div></div> : <div className="app-shell"><aside className="sidebar"><Brand onHome={() => navigate('04')} /><span className="nav-label">YOUR SPACE</span><nav>{screens.filter(item => !item.public).map(item => <button key={item.id} className={`nav-item ${screen === item.id ? 'selected' : ''}`} onClick={() => navigate(item.id)}><span className="nav-icon">{item.id === '04' || item.id === '05' ? 'S' : item.id === '09' ? 'F' : item.id === '10' ? 'R' : 'N'}</span><span>{item.name}</span></button>)}</nav><div className="sidebar-bottom"><div className="sidebar-profile"><Avatar person={currentUser} size="small" /><span><strong>{currentUser.name}</strong><small>My account</small></span></div><button className="logout-link" onClick={() => navigate('01')}>Back to welcome</button></div></aside><div className="main-wrap"><header className="topbar"><div className="breadcrumbs"><span>My space</span><b>/</b><strong>{screens.find(item => item.id === screen)?.name}</strong></div><button className="top-icon" onClick={() => navigate('11')} aria-label="Notifications">N</button><span className="top-avatar"><Avatar person={currentUser} size="small" /></span></header><main className="main-content">{networkError && <p role="alert" className="api-warning">{networkError}</p>}{renderScreen()}</main><footer className="app-footer"><span>Smart Social prototype</span><span>Built around good connections.</span></footer></div><div className="screen-switcher"><span>PROTOTYPE</span>{screens.filter(item => !item.public).map(item => <button className={screen === item.id ? 'active' : ''} key={item.id} onClick={() => navigate(item.id)}>{item.id}</button>)}</div></div>;
}

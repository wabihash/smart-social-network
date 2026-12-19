import { useMemo, useState } from 'react';
import { currentUser, incomingRequests, initialNotifications, people } from './data.js';

const screens = [
  { id: '01', name: 'Sign up', icon: '＋', public: true },
  { id: '02', name: 'Log in', icon: '↗', public: true },
  { id: '03', name: 'Home', icon: '⌂' },
  { id: '04', name: 'Discover', icon: '⌕' },
  { id: '05', name: 'Profile', icon: '◉' },
  { id: '09', name: 'Friends', icon: '♧' },
  { id: '10', name: 'Requests', icon: '⇄', count: 3 },
  { id: '11', name: 'Notifications', icon: '♢', count: 2 },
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

function PersonCard({ person, action, onProfile, compact = false }) {
  return (
    <article className={`person-card ${compact ? 'compact' : ''}`}>
      <button className="person-summary" onClick={() => onProfile(person.id)}>
        <Avatar person={person} />
        <span className="person-copy"><strong>{person.name}</strong><span>{person.role}</span>
          {person.mutual > 0 && <small>{person.mutual} mutual {person.mutual === 1 ? 'friend' : 'friends'}</small>}
        </span>
      </button>
      {action}
    </article>
  );
}

function AuthScreen({ mode, onMode, onDone }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const isSignup = mode === '01';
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
            {isSignup && <label>Full name<input required autoComplete="name" value={name} onChange={e => setName(e.target.value)} placeholder="Your name" /></label>}
            <label>Email address<input required type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" /></label>
            <label>Password<input required minLength="8" type="password" autoComplete={isSignup ? 'new-password' : 'current-password'} value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 8 characters" /></label>
            {!isSignup && <button type="button" className="text-link forgot">Forgot password?</button>}
            <Button type="submit">{isSignup ? 'Create account' : 'Log in'} <span aria-hidden="true">→</span></Button>
          </form>
          <p className="auth-switch">{isSignup ? 'Already have an account?' : 'New to Smart Social?'} <button className="text-link" onClick={() => onMode(isSignup ? '02' : '01')}>{isSignup ? 'Log in' : 'Create an account'}</button></p>
          <p className="legal">By continuing, you agree to our <a href="#terms">Terms</a> and <a href="#privacy">Privacy Policy</a>.</p>
        </div>
      </section>
    </main>
  );
}

function HomeScreen({ onProfile, onNavigate, dismissed, setDismissed, connections, setConnections }) {
  const suggestions = people.filter(p => p.id !== currentUser.id && !currentUser.friends.includes(p.id) && !connections.includes(p.id) && !dismissed.includes(p.id)).sort((a, b) => b.mutual - a.mutual).slice(0, 3);
  return <>
    <div className="welcome-banner"><div><span className="eyebrow light">SATURDAY, DECEMBER 19</span><h1>Good morning, Abel <span>✳</span></h1><p>Here are a few people you might know.</p></div><div className="banner-art"><span className="banner-dot dot-a" /><span className="banner-dot dot-b" /><span className="banner-dot dot-c" /><span className="banner-ring" /></div></div>
    <div className="home-grid"><section className="content-column"><div className="section-heading"><div><span className="eyebrow">YOUR NEXT CONNECTION</span><h2>People you may know</h2></div><button className="text-link" onClick={() => onNavigate('04')}>See all <span>→</span></button></div>
      <div className="suggestion-grid">{suggestions.map(p => <article className="suggestion-card" key={p.id}><button className="dismiss" title="Dismiss suggestion" onClick={() => setDismissed([...dismissed, p.id])}>×</button><button className="suggestion-person" onClick={() => onProfile(p.id)}><Avatar person={p} size="large" /><strong>{p.name}</strong><span>{p.role}</span><small>{p.mutual} mutual {p.mutual === 1 ? 'friend' : 'friends'}</small></button><Button onClick={() => setConnections([...connections, p.id])}>＋ Add friend</Button></article>)}</div>
      <div className="section-heading lower-heading"><div><span className="eyebrow">YOUR CIRCLE</span><h2>People to catch up with</h2></div><button className="text-link" onClick={() => onNavigate('09')}>View friends <span>→</span></button></div>
      <div className="friend-preview">{people.filter(p => currentUser.friends.includes(p.id)).map(p => <button className="friend-chip" key={p.id} onClick={() => onProfile(p.id)}><Avatar person={p} size="small" /><span>{p.name.split(' ')[0]}</span><i /></button>)}</div>
    </section><aside className="side-column"><div className="mini-profile"><div className="mini-profile-top"><Avatar person={currentUser} size="large" /><span className="online-pill">● Online</span></div><h3>{currentUser.name}</h3><p>{currentUser.role} · {currentUser.city}</p><div className="profile-stats"><div><strong>{currentUser.friends.length}</strong><span>Friends</span></div><div><strong>3</strong><span>Requests</span></div></div><Button variant="outline" onClick={() => onNavigate('05')}>View profile</Button></div>
      <div className="tip-card"><span className="tip-icon">✦</span><span className="eyebrow">A GOOD PLACE TO START</span><h3>Friendship grows from a hello.</h3><p>Send a request to someone you know and start a new conversation.</p><button className="text-link" onClick={() => onNavigate('04')}>Find people <span>→</span></button></div></aside></div>
  </>;
}

function DiscoverScreen({ onProfile, connections, setConnections, dismissed, setDismissed }) {
  const [query, setQuery] = useState('');
  const [sort, setSort] = useState('mutual');
  const results = useMemo(() => people.filter(p => p.id !== currentUser.id && !connections.includes(p.id) && !dismissed.includes(p.id) && p.name.toLowerCase().includes(query.trim().toLowerCase())).sort((a, b) => sort === 'mutual' ? b.mutual - a.mutual : a.name.localeCompare(b.name)), [query, sort, connections, dismissed]);
  return <><div className="page-heading"><span className="eyebrow">YOUR NEXT HELLO</span><h1>Find your people</h1><p>Good connections are closer than you think.</p></div><div className="discover-tools"><label className="search-box"><span>⌕</span><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search by name" aria-label="Search by name" />{query && <button onClick={() => setQuery('')} aria-label="Clear search">×</button>}</label><label className="sort-select">Sort by <select value={sort} onChange={e => setSort(e.target.value)}><option value="mutual">Most mutual friends</option><option value="name">Name A to Z</option></select></label></div>
    <div className="results-caption">{results.length} {results.length === 1 ? 'person' : 'people'} to discover</div><div className="discover-list">{results.map(p => <PersonCard key={p.id} person={p} onProfile={onProfile} action={<><Button onClick={() => setConnections([...connections, p.id])}>＋ Add friend</Button><button className="icon-button" aria-label={`Dismiss ${p.name}`} onClick={() => setDismissed([...dismissed, p.id])}>×</button></>} />)}{!results.length && <div className="empty-state"><span>⌕</span><h3>No matches yet</h3><p>Try a different name or clear your search.</p></div>}</div>
  </>;
}

function ProfileScreen({ profileId, onProfile, connections, setConnections, onBack }) {
  const person = people.find(p => p.id === profileId) || currentUser;
  const isSelf = person.id === currentUser.id;
  const isFriend = connections.includes(person.id) || currentUser.friends.includes(person.id);
  const sharedFriends = isSelf ? currentUser.friends : person.friends.filter(id => currentUser.friends.includes(id));
  return <><button className="back-link" onClick={onBack}>← Back</button><section className="profile-cover"><div className="cover-shape" /></section><section className="profile-detail"><Avatar person={person} size="profile" /><div className="profile-detail-main"><div className="profile-title"><div><h1>{person.name}</h1><p>{person.role} <span>·</span> {person.city}</p></div>{!isSelf && <Button variant={isFriend ? 'outline' : 'primary'} onClick={() => !isFriend && setConnections([...connections, person.id])}>{isFriend ? '✓ Friends' : '＋ Add friend'}</Button>}</div><p className="profile-bio">Enjoys meeting thoughtful people and building things that bring communities closer together.</p><div className="profile-fact-row"><span>♧ <strong>{person.friends.length + (isFriend ? 1 : 0)}</strong> friends</span><span>⌖ <strong>{person.mutual}</strong> mutual friends</span><span>◷ Joined recently</span></div></div></section><section className="shared-section"><div className="section-heading"><div><span className="eyebrow">YOUR CONNECTION</span><h2>{isSelf ? 'Your friends' : 'People you both know'}</h2></div></div><div className="discover-list">{sharedFriends.map(id => people.find(p => p.id === id)).filter(Boolean).slice(0, 3).map(p => <PersonCard key={p.id} person={p} compact onProfile={onProfile} action={<span className="mutual-tag">{isSelf ? 'Friend' : 'Mutual friend'}</span>} />)}</div></section></>;
}

function FriendsScreen({ connections, onProfile }) {
  const friendIds = [...new Set([...currentUser.friends, ...connections])];
  return <><div className="page-heading"><span className="eyebrow">YOUR CIRCLE</span><h1>Friends</h1><p>The people who make your network yours.</p></div><div className="stat-strip"><div><strong>{friendIds.length}</strong><span>Friends</span></div><div><strong>{friendIds.filter(id => people.find(p => p.id === id)?.city === currentUser.city).length}</strong><span>In your city</span></div><div><strong>{incomingRequests.length}</strong><span>New requests</span></div></div><div className="section-heading"><div><span className="eyebrow">ALL CONNECTIONS</span><h2>People you know</h2></div></div><div className="discover-list">{friendIds.map(id => people.find(p => p.id === id)).filter(Boolean).map(p => <PersonCard key={p.id} person={p} onProfile={onProfile} action={<button className="icon-button" aria-label={`Open ${p.name}`} onClick={() => onProfile(p.id)}>→</button>} />)}</div></>;
}

function RequestsScreen({ onProfile, connections, setConnections }) {
  const [removed, setRemoved] = useState([]);
  const [tab, setTab] = useState('received');
  const requests = incomingRequests.filter(p => !removed.includes(p.id));
  const sent = people.filter(p => [5, 8].includes(p.id) && !connections.includes(p.id));
  return <><div className="page-heading"><span className="eyebrow">GOOD THINGS START HERE</span><h1>Friend requests</h1><p>Say hello to someone new in your circle.</p></div><div className="request-tabs"><button className={tab === 'received' ? 'selected' : ''} onClick={() => setTab('received')}>Received <span>{requests.length}</span></button><button className={tab === 'sent' ? 'selected' : ''} onClick={() => setTab('sent')}>Sent <span>{sent.length}</span></button></div><div className="discover-list">{tab === 'received' ? requests.map(req => { const person = people.find(p => p.id === req.id); return <article className="request-card" key={req.id}><button className="person-summary" onClick={() => onProfile(req.id)}><Avatar person={person} /><span className="person-copy"><strong>{person.name}</strong><span>{person.role}</span><small>{req.note}</small></span></button><div className="request-actions"><Button onClick={() => { setConnections([...connections, req.id]); setRemoved([...removed, req.id]); }}>Accept</Button><Button variant="outline" onClick={() => setRemoved([...removed, req.id])}>Decline</Button></div></article>; }) : sent.map(person => <PersonCard key={person.id} person={person} onProfile={onProfile} action={<span className="mutual-tag">Request sent</span>} />)}{!(tab === 'received' ? requests.length : sent.length) && <div className="empty-state"><span>OK</span><h3>All caught up</h3><p>New requests will show up here.</p></div>}</div></>;
}

function NotificationsScreen() {
  const [items, setItems] = useState(initialNotifications);
  function markRead() { setItems(items.map(item => ({ ...item, unread: false }))); }
  return <><div className="page-heading notification-heading"><div><span className="eyebrow">YOUR LATEST UPDATES</span><h1>Notifications</h1><p>Small moments from your growing circle.</p></div><button className="text-link" onClick={markRead}>Mark all as read</button></div><div className="notification-list">{items.map(item => { const person = people.find(p => p.id === item.personId); return <article className={`notification-item ${item.unread ? 'unread' : ''}`} key={item.id}><Avatar person={person} /><p><strong>{person.name}</strong> {item.text}<small>{item.time}</small></p>{item.unread && <span className="unread-dot" aria-label="Unread" />}</article>; })}</div><div className="notification-note"><span>✦</span><p>That is everything for now.<br /><small>We will let you know when something new happens.</small></p></div></>;
}

export default function App() {
  const [screen, setScreen] = useState('01');
  const [previousScreen, setPreviousScreen] = useState('03');
  const [profileId, setProfileId] = useState(currentUser.id);
  const [connections, setConnections] = useState([]);
  const [dismissed, setDismissed] = useState([]);
  function openProfile(id) { setPreviousScreen(screen); setProfileId(id); setScreen('05'); }
  function navigate(id) { setScreen(id); }
  function renderScreen() {
    if (screen === '01' || screen === '02') return <AuthScreen mode={screen} onMode={navigate} onDone={() => navigate('03')} />;
    if (screen === '03') return <HomeScreen onProfile={openProfile} onNavigate={navigate} dismissed={dismissed} setDismissed={setDismissed} connections={connections} setConnections={setConnections} />;
    if (screen === '04') return <DiscoverScreen onProfile={openProfile} connections={connections} setConnections={setConnections} dismissed={dismissed} setDismissed={setDismissed} />;
    if (screen === '05') return <ProfileScreen profileId={profileId} onProfile={openProfile} connections={connections} setConnections={setConnections} onBack={() => navigate(previousScreen === '05' ? '03' : previousScreen)} />;
    if (screen === '09') return <FriendsScreen connections={connections} onProfile={openProfile} />;
    if (screen === '10') return <RequestsScreen onProfile={openProfile} connections={connections} setConnections={setConnections} />;
    if (screen === '11') return <NotificationsScreen />;
    return null;
  }
  const isAuth = screen === '01' || screen === '02';
  return isAuth ? <div className="auth-shell">{renderScreen()}<div className="screen-switcher"><span>Prototype screens</span>{screens.map(s => <button className={screen === s.id ? 'active' : ''} key={s.id} onClick={() => navigate(s.id)}>{s.id} {s.name}</button>)}</div></div> : <div className="app-shell"><aside className="sidebar"><Brand onHome={() => navigate('03')} /><span className="nav-label">YOUR SPACE</span><nav>{screens.filter(s => !s.public).map(s => <button key={s.id} className={`nav-item ${screen === s.id ? 'selected' : ''}`} onClick={() => navigate(s.id)}><span className="nav-icon">{s.icon}</span><span>{s.name}</span>{s.count && <small>{s.count}</small>}</button>)}</nav><div className="sidebar-bottom"><div className="sidebar-profile"><Avatar person={currentUser} size="small" /><span><strong>{currentUser.name}</strong><small>My account</small></span><button onClick={() => navigate('05')} aria-label="Open my profile">···</button></div><button className="logout-link" onClick={() => navigate('02')}>↗ <span>Log out</span></button></div></aside><div className="main-wrap"><header className="topbar"><div className="breadcrumbs"><span>My space</span><b>/</b><strong>{screens.find(s => s.id === screen)?.name || 'Profile'}</strong></div><label className="top-search"><span>⌕</span><input placeholder="Search people" aria-label="Search people" onFocus={() => navigate('04')} onChange={() => {}} /></label><button className="top-icon" onClick={() => navigate('11')} aria-label="Notifications">♢<i /></button><button className="top-avatar" onClick={() => openProfile(currentUser.id)}><Avatar person={currentUser} size="small" /></button></header><main className="main-content">{renderScreen()}</main><footer className="app-footer"><span>© 2026 Smart Social</span><span>Built around good connections.</span></footer></div><div className="screen-switcher"><span>PROTOTYPE</span>{screens.map(s => <button className={screen === s.id ? 'active' : ''} key={s.id} onClick={() => navigate(s.id)}>{s.id}</button>)}</div></div>;
}

import React, { useState } from 'react';
import { login, signup } from '../api.js';
import { BackHeader, Message, Shell, go } from '../components/Layout.jsx';
import { bfsLayers } from '../lib/helpers.js';

// Screen 01: the dark green welcome screen. The drawing plays breadth-first
// search in a loop: it starts at you, reaches your friends, then their friends.
// Selam, a friend of two of your friends, ends up as the suggestion.
const CENTER = [180, 160];
const RINGS = [150, 230]; // everyone in layer 1 or 2 sits on that layer's ring
const PEOPLE = [
  { id: 'You', at: CENTER, fill: '#fff', ink: '#0d4a3e', r: 36 },
  { id: 'Ruth', at: [74, 54], fill: '#e1e2f6', ink: '#3b4a9a', r: 31 },
  { id: 'Liya', at: [295, 63], fill: '#f6dbe1', ink: '#8a2f45', r: 31 },
  { id: 'Abenet', at: [58, 247], fill: '#bfe3d4', ink: '#0d4a3e', r: 31 },
  { id: 'Dawit', at: [200, -69], fill: '#bfe3d4', ink: '#0d4a3e', r: 29 },
  { id: 'Abigail', at: [160, 389], fill: '#bfe3d4', ink: '#0d4a3e', r: 29 },
  { id: 'Selam', at: [395, 239], ink: '#f2c46d', r: 31, suggested: true },
];
const FRIENDSHIPS = [['You', 'Ruth'], ['You', 'Liya'], ['You', 'Abenet'], ['Ruth', 'Dawit'], ['Abenet', 'Abigail'], ['Liya', 'Selam'], ['Ruth', 'Selam']];
const LAYER = bfsLayers('You', FRIENDSHIPS);
const PLACE = Object.fromEntries(PEOPLE.map(person => [person.id, person.at]));
const CAPTIONS = ['Layer 0: start at you', 'Layer 1: your friends', 'Layer 2: friends of friends', 'Selam is suggested: 2 mutual friends'];

function WelcomeArt() {
  // The layer-0, layer-1 and layer-2 classes decide when each piece appears (app.css).
  const [cx, cy] = CENTER;
  return (
    <svg className="ss-welcome-art" viewBox="-30 -105 510 580" aria-hidden="true">
      <defs>
        <radialGradient id="ss-glow"><stop offset="0" stopColor="#fff" stopOpacity=".55" /><stop offset="1" stopColor="#fff" stopOpacity="0" /></radialGradient>
      </defs>
      {RINGS.map(r => <circle key={r} className="ring" cx={cx} cy={cy} r={r} />)}
      {RINGS.map((r, i) => <circle key={r} className={`wave layer-${i + 1}`} cx={cx} cy={cy} r={r} />)}
      {FRIENDSHIPS.map(([from, to]) => {
        // Pairs are listed closest to you first, so each line grows outward.
        const [x1, y1] = PLACE[from];
        const [x2, y2] = PLACE[to];
        const line = { x1, y1, x2, y2 };
        return (
          <g key={from + to}>
            <line className="path" {...line} />
            <line className={`link layer-${LAYER[to]}${to === 'Selam' ? ' hint' : ''}`} {...line} style={{ transformOrigin: `${x1}px ${y1}px` }} />
          </g>
        );
      })}
      <circle className="glow" cx={cx} cy={cy} r="70" />
      {PEOPLE.map(({ id, at: [x, y], fill, ink, r, suggested }) => (
        <g key={id}>
          <circle className="base" cx={x} cy={y} r={r * 0.8} />
          <g className={`person layer-${LAYER[id]}`} style={{ transformOrigin: `${x}px ${y}px` }}>
            <circle className={suggested ? 'sugg' : 'node'} cx={x} cy={y} r={r} style={{ fill }} />
            <text x={x} y={y} fill={ink} style={{ fontSize: id === 'You' ? 18 : 13 }}>{id}</text>
          </g>
        </g>
      ))}
      <g className="tag-group">
        <rect className="tag" x="320" y="284" width="150" height="32" rx="16" />
        <text className="tag-text" x="395" y="300">2 mutual friends</text>
      </g>
      {CAPTIONS.map((caption, i) => <text key={caption} className={`caption caption-${i}`} x={cx} y="452" fill="#fff">{caption}</text>)}
    </svg>
  );
}

export function WelcomeScreen() {
  return (
    <Shell dark>
      <div className="ss-welcome">
        <WelcomeArt />
        <div className="ss-welcome-copy">
          <h1>Smart Social Network</h1>
          <p>Find people you may know through the friends you already share.</p>
        </div>
        <div className="ss-stack">
          <button className="ss-button ss-button-white" onClick={() => go('02')}>Get started</button>
          <button className="ss-button ss-button-ghost" onClick={() => go('03')}>I already have an account</button>
        </div>
      </div>
    </Shell>
  );
}

// Same rule as POST /auth/signup: new accounts must use Gmail.
const GMAIL = /^[a-z0-9._%+-]+@gmail\.com$/i;

function AuthForm({ mode, onSignedIn }) {
  const isSignup = mode === 'signup';
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError('');
    if (isSignup && !name.trim()) return setError('Enter your full name.');
    if (isSignup && !GMAIL.test(email.trim())) return setError('Use a Gmail address, like you@gmail.com.');
    if (isSignup && password.length < 8) return setError('Password must be at least 8 characters.');
    setBusy(true);
    try {
      const user = isSignup ? await signup(name.trim(), email.trim(), password) : await login(email.trim(), password);
      onSignedIn(user);
    } catch (err) {
      if (isSignup && err.status === 409) setError('That email already has an account. Log in instead.');
      else if (!isSignup && err.status === 401) setError('Wrong email or password.');
      else setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Shell>
      <BackHeader title="" back="01" />
      <div className="ss-auth">
        <h1>{isSignup ? 'Create your account' : 'Welcome back'}</h1>
        <p className="ss-muted">{isSignup ? 'It takes a minute. Your friends will find you by name.' : 'Log in to see who you may know.'}</p>
        <form className="ss-form" onSubmit={submit} noValidate>
          {isSignup && (
            <label>Full name
              <input value={name} onChange={e => setName(e.target.value)} autoComplete="name" placeholder="Your full name" required />
            </label>
          )}
          <label>Email
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" placeholder="you@gmail.com" required />
          </label>
          <label>Password
            <input type="password" value={password} onChange={e => setPassword(e.target.value)}
              autoComplete={isSignup ? 'new-password' : 'current-password'} placeholder={isSignup ? 'At least 8 characters' : 'Your password'} required />
          </label>
          <Message>{error}</Message>
          <button className="ss-button ss-button-primary" type="submit" disabled={busy}>
            {busy ? 'Please wait…' : isSignup ? 'Create account' : 'Log in'}
          </button>
        </form>
        <p className="ss-switch">
          {isSignup ? 'Already have an account? ' : 'New here? '}
          <a href={isSignup ? '#03' : '#02'}>{isSignup ? 'Log in' : 'Create an account'}</a>
        </p>
      </div>
    </Shell>
  );
}

// Screen 02
export function SignUpScreen({ onSignedIn }) {
  return <AuthForm mode="signup" onSignedIn={onSignedIn} />;
}

// Screen 03
export function LogInScreen({ onSignedIn }) {
  return <AuthForm mode="login" onSignedIn={onSignedIn} />;
}

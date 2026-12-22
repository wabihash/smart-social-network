import React, { useState } from 'react';
import { login, signup } from '../api.js';
import { BackHeader, Message, Shell, go } from '../components/Layout.jsx';

// Screen 01: the dark green welcome screen with the small network drawing.
export function WelcomeScreen() {
  // You in the middle, your friends around you, and Selam, a friend of two
  // friends, shown as a suggestion with "2 mutual friends".
  const you = [180, 160];
  const friends = [
    { at: [60, 40], text: 'RK', fill: '#e1e2f6', ink: '#3b4a9a', r: 26 },
    { at: [310, 50], text: 'LD', fill: '#f6dbe1', ink: '#8a2f45', r: 26 },
    { at: [40, 260], text: 'AK', fill: '#bfe3d4', ink: '#0d4a3e', r: 22 },
    { at: [200, -40], text: 'DA', fill: '#bfe3d4', ink: '#0d4a3e', r: 20 },
    { at: [160, 360], text: 'AM', fill: '#bfe3d4', ink: '#0d4a3e', r: 18 },
  ];
  const lines = [[you, friends[0].at], [you, friends[1].at], [you, friends[2].at], [friends[0].at, friends[3].at], [friends[1].at, friends[3].at], [friends[2].at, friends[4].at]];
  const suggestion = [380, 240];
  return (
    <Shell dark>
      <div className="ss-welcome">
        <svg className="ss-welcome-art" viewBox="-30 -90 480 500" aria-hidden="true">
          <defs>
            <radialGradient id="ss-glow"><stop offset="0" stopColor="#fff" stopOpacity=".55" /><stop offset="1" stopColor="#fff" stopOpacity="0" /></radialGradient>
          </defs>
          {[150, 230].map(r => <circle key={r} className="ring" cx={you[0]} cy={you[1]} r={r} />)}
          {lines.map(([a, b], i) => <line key={i} className="link" x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} />)}
          <line className="hint" x1={friends[1].at[0]} y1={friends[1].at[1]} x2={suggestion[0]} y2={suggestion[1]} />
          <line className="hint soft" x1={friends[0].at[0]} y1={friends[0].at[1]} x2={suggestion[0]} y2={suggestion[1]} />
          <circle className="glow" cx={you[0]} cy={you[1]} r="70" />
          <circle className="you" cx={you[0]} cy={you[1]} r="34" />
          <text x={you[0]} y={you[1]} fill="#0d4a3e" style={{ fontSize: 17 }}>YOU</text>
          {friends.map(f => (
            <g key={f.text}>
              <circle className="node" cx={f.at[0]} cy={f.at[1]} r={f.r} style={{ fill: f.fill }} />
              <text x={f.at[0]} y={f.at[1]} fill={f.ink} style={{ fontSize: f.r > 24 ? 15 : 12 }}>{f.text}</text>
            </g>
          ))}
          <circle className="sugg" cx={suggestion[0]} cy={suggestion[1]} r="28" />
          <text x={suggestion[0]} y={suggestion[1]} fill="#f2c46d">SB</text>
          <rect className="tag" x={suggestion[0] - 75} y={suggestion[1] + 42} width="150" height="32" rx="16" />
          <text className="tag-text" x={suggestion[0]} y={suggestion[1] + 58}>2 mutual friends</text>
        </svg>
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
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" placeholder="you@example.com" required />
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

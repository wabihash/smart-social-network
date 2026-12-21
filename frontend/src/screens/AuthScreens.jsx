import React, { useState } from 'react';
import { login, signup } from '../api.js';
import { BackHeader, Message, Shell, go } from '../components/Layout.jsx';

// Screen 01: the dark green welcome screen with the small network drawing.
export function WelcomeScreen() {
  const dots = [[60, 70], [150, 40], [235, 85], [110, 150], [205, 170], [285, 150], [40, 190], [160, 235]];
  const lines = [[0, 1], [1, 2], [0, 3], [1, 3], [3, 4], [2, 4], [2, 5], [4, 5], [0, 6], [3, 6], [4, 7], [3, 7]];
  return (
    <Shell dark>
      <div className="ss-welcome">
        <svg className="ss-welcome-art" viewBox="0 0 320 270" aria-hidden="true">
          {lines.map(([a, b]) => <line key={`${a}-${b}`} x1={dots[a][0]} y1={dots[a][1]} x2={dots[b][0]} y2={dots[b][1]} />)}
          {dots.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={i === 3 ? 15 : 9} className={i === 3 ? 'me' : ''} />)}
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

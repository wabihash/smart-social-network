import React from 'react';
import Icon from './Icons.jsx';
import { activeTab } from '../lib/helpers.js';

export function go(screen, param) {
  window.location.hash = param ? `#${screen}/${param}` : `#${screen}`;
}

// Back arrow plus a title, used on every inner screen.
export function BackHeader({ title, back = '04', action = null }) {
  return (
    <header className="ss-back-header">
      <button className="ss-icon-button" onClick={() => (back === 'history' ? window.history.back() : go(back))} aria-label="Back">
        <Icon name="back" />
      </button>
      <h1>{title}</h1>
      <span className="ss-header-action">{action}</span>
    </header>
  );
}

const TABS = [
  { key: 'home', label: 'Home', screen: '04', icon: 'home' },
  { key: 'search', label: 'Search', screen: '06', icon: 'search' },
  { key: 'suggestions', label: 'Suggestions', screen: '05', icon: 'people' },
  { key: 'profile', label: 'Profile', screen: '15', icon: 'user' },
];

export function BottomBar({ screen }) {
  const active = activeTab(screen);
  return (
    <nav className="ss-bottom-bar" aria-label="Main">
      {TABS.map(tab => (
        <a key={tab.key} href={`#${tab.screen}`} className={active === tab.key ? 'active' : ''}
          aria-current={active === tab.key ? 'page' : undefined}>
          <Icon name={tab.icon} />
          <span>{tab.label}</span>
        </a>
      ))}
    </nav>
  );
}

// The phone-width column every screen sits in.
export function Phone({ children, bar = false, screen, dark = false }) {
  return (
    <div className="ss-page">
      <div className={`ss-phone ${dark ? 'ss-phone-dark' : ''} ${bar ? 'ss-has-bar' : ''}`}>
        <div className="ss-screen">{children}</div>
        {bar && <BottomBar screen={screen} />}
      </div>
    </div>
  );
}

export function Message({ kind = 'error', children }) {
  if (!children) return null;
  return <p className={`ss-message ss-message-${kind}`} role={kind === 'error' ? 'alert' : 'status'}>{children}</p>;
}

// One settings-style row with an icon and a ">" at the end.
export function MenuRow({ icon, label, hint, href, onClick, badge }) {
  const content = (
    <>
      <span className="ss-row-icon"><Icon name={icon} size={20} /></span>
      <span className="ss-row-label">{label}{hint && <small>{hint}</small>}</span>
      {badge ? <span className="ss-badge">{badge}</span> : null}
      <Icon name="chevron" size={18} />
    </>
  );
  return href ? <a className="ss-menu-row" href={href}>{content}</a> : <button className="ss-menu-row" onClick={onClick}>{content}</button>;
}

import React, { useEffect, useState } from 'react';
import Avatar from './Avatar.jsx';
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

export function BottomBar({ screen, onMenu, menuOpen }) {
  const active = menuOpen ? 'menu' : activeTab(screen);
  return (
    <nav className="ss-bottom-bar" aria-label="Main">
      {TABS.map(tab => (
        <a key={tab.key} href={`#${tab.screen}`} className={active === tab.key ? 'active' : ''}
          aria-current={active === tab.key ? 'page' : undefined}>
          <Icon name={tab.icon} />
          <span>{tab.label}</span>
        </a>
      ))}
      <button type="button" className={active === 'menu' ? 'active' : ''} onClick={onMenu}
        aria-label="Open the menu" aria-expanded={menuOpen} aria-controls="ss-menu">
        <Icon name="menu" />
        <span>Menu</span>
      </button>
    </nav>
  );
}

// Every screen that needs no extra id, grouped like the Settings page.
export const MENU_GROUPS = [
  { title: 'Your network', items: [
    { screen: '04', label: 'Home', icon: 'home' },
    { screen: '06', label: 'Search people', icon: 'search' },
    { screen: '05', label: 'People you may know', icon: 'people' },
    { screen: '09', label: 'My friends', icon: 'user' },
    { screen: '10', label: 'Friend requests', icon: 'request' },
    { screen: '11', label: 'Notifications', icon: 'bell' },
    { screen: '12', label: 'My network', icon: 'network' },
    { screen: '13', label: 'Dismissed', icon: 'hidden' },
  ] },
  { title: 'Account and data', items: [
    { screen: '14', label: 'Edit profile', icon: 'edit' },
    { screen: '15', label: 'Settings', icon: 'settings' },
    { screen: '16', label: 'Load data', icon: 'upload' },
    { screen: '17', label: 'Performance', icon: 'chart' },
  ] },
];

// The side menu: opened by the Menu tab, closed by X, a tap outside, Escape,
// or by choosing a screen.
export function SideMenu({ open, onClose, screen, user, photoVersion, onLogOut }) {
  useEffect(() => {
    if (!open) return undefined;
    const onKey = event => { if (event.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="ss-menu-layer">
      <div className="ss-menu-dim" onClick={onClose} aria-hidden="true" />
      <aside id="ss-menu" className="ss-side-menu" role="dialog" aria-modal="true" aria-label="Menu">
        <div className="ss-side-head">
          <Avatar person={user} me size={44} version={photoVersion} />
          <span className="ss-side-name"><strong>{user?.name}</strong><small>{user?.email}</small></span>
          <button type="button" className="ss-icon-button ss-side-close" onClick={onClose} aria-label="Close the menu" autoFocus>
            <Icon name="close" size={20} />
          </button>
        </div>
        <nav className="ss-side-list">
          {MENU_GROUPS.map(group => (
            <div key={group.title}>
              <h2 className="ss-side-group">{group.title}</h2>
              {group.items.map(item => (
                <a key={item.screen} href={`#${item.screen}`} onClick={onClose}
                  className={`ss-side-item ${screen === item.screen ? 'active' : ''}`}
                  aria-current={screen === item.screen ? 'page' : undefined}>
                  <Icon name={item.icon} size={20} />
                  <span>{item.label}</span>
                </a>
              ))}
            </div>
          ))}
          <button type="button" className="ss-side-item ss-side-logout" onClick={() => { onClose(); onLogOut?.(); }}>
            <Icon name="logout" size={20} /><span>Log out</span>
          </button>
        </nav>
      </aside>
    </div>
  );
}

// The phone-width column every screen sits in.
export function Phone({ children, bar = false, screen, dark = false, user, photoVersion, onLogOut }) {
  const [menuOpen, setMenuOpen] = useState(false);
  useEffect(() => { setMenuOpen(false); }, [screen]);
  const close = React.useCallback(() => setMenuOpen(false), []);
  return (
    <div className="ss-page">
      <div className={`ss-phone ${dark ? 'ss-phone-dark' : ''} ${bar ? 'ss-has-bar' : ''}`}>
        <div className="ss-screen">{children}</div>
        {bar && <BottomBar screen={screen} menuOpen={menuOpen} onMenu={() => setMenuOpen(!menuOpen)} />}
        {bar && <SideMenu open={menuOpen} onClose={close} screen={screen} user={user} photoVersion={photoVersion} onLogOut={onLogOut} />}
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

import React from 'react';
import Avatar from './Avatar.jsx';
import Icon from './Icons.jsx';

export function go(screen, param) {
  window.location.hash = param ? `#${screen}/${param}` : `#${screen}`;
}

// The screens visited in this tab, so the back arrow returns to the screen
// you actually came from (Home, the menu, a notification...). If you opened
// a screen directly, for example after a refresh, there is nothing to go back
// to, so the arrow goes to that screen's usual parent instead.
const trail = typeof window === 'undefined' ? [] : [window.location.hash];
if (typeof window !== 'undefined') {
  window.addEventListener('hashchange', () => {
    const hash = window.location.hash;
    if (trail.length > 1 && trail[trail.length - 2] === hash) trail.pop();
    else if (trail[trail.length - 1] !== hash) trail.push(hash);
  });
}

export function goBack(fallback = '04') {
  if (trail.length > 1) window.history.back();
  else go(fallback);
}

// Back arrow plus a title, used on every inner screen.
export function BackHeader({ title, back = '04', action = null }) {
  return (
    <header className="ss-back-header">
      <button className="ss-icon-button" onClick={() => goBack(back)} aria-label="Back">
        <Icon name="back" />
      </button>
      <h1>{title}</h1>
      <span className="ss-header-action">{action}</span>
    </header>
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

// Screens 07 and 08 are opened from a suggestion, so they light up that item.
function sideActive(screen) {
  return screen === '07' || screen === '08' ? '05' : screen;
}

// The menu on the left, always shown once you are logged in.
export function Sidebar({ screen, user, photoVersion, onLogOut }) {
  const active = sideActive(screen);
  return (
    <aside id="ss-menu" className="ss-sidebar" aria-label="Menu">
      <a className="ss-brand" href="#04">
        <span className="ss-brand-mark"><Icon name="network" size={20} /></span>
        <span>Smart Social Network</span>
      </a>
      <nav className="ss-side-list">
        {MENU_GROUPS.map(group => (
          <div key={group.title}>
            <h2 className="ss-side-group">{group.title}</h2>
            {group.items.map(item => (
              <a key={item.screen} href={`#${item.screen}`}
                className={`ss-side-item ${active === item.screen ? 'active' : ''}`}
                aria-current={active === item.screen ? 'page' : undefined}>
                <Icon name={item.icon} size={20} />
                <span>{item.label}</span>
              </a>
            ))}
          </div>
        ))}
      </nav>
      <div className="ss-side-foot">
        <a className="ss-side-user" href="#14">
          <Avatar person={user} me size={40} version={photoVersion} />
          <span className="ss-side-name"><strong>{user?.name}</strong><small>{user?.email}</small></span>
        </a>
        <button type="button" className="ss-side-item ss-side-logout" onClick={() => onLogOut?.()}>
          <Icon name="logout" size={20} /><span>Log out</span>
        </button>
      </div>
    </aside>
  );
}

// The whole browser window: the sidebar (when logged in) and the screen.
// Screens that are not logged in (welcome, log in, sign up) use the full
// width on their own.
export function Shell({ children, bar = false, screen, dark = false, user, photoVersion, onLogOut }) {
  if (dark) return <div className="ss-page ss-page-dark">{children}</div>;
  if (!bar) return <div className="ss-page ss-page-plain"><main className="ss-screen ss-screen-public">{children}</main></div>;
  return (
    <div className="ss-page ss-app">
      <Sidebar screen={screen} user={user} photoVersion={photoVersion} onLogOut={onLogOut} />
      <main className="ss-screen">{children}</main>
    </div>
  );
}

// A friendly message for an empty list: an icon, a short title, a hint and
// an optional button or link.
export function EmptyState({ icon = 'people', title, children, action = null }) {
  return (
    <div className="ss-empty" role="status">
      <span className="ss-empty-icon"><Icon name={icon} size={26} /></span>
      <strong className="ss-empty-title">{title}</strong>
      {children && <p>{children}</p>}
      {action}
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

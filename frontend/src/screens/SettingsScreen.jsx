import React from 'react';
import Avatar from '../components/Avatar.jsx';
import Icon from '../components/Icons.jsx';
import { MenuRow } from '../components/Layout.jsx';

// Screen 15: profile and settings menu.
export default function SettingsScreen({ user, photoVersion, onLogOut }) {
  return (
    <div className="ss-settings">
      <header className="ss-profile-header">
        <Avatar person={user} me size={64} version={photoVersion} />
        <div>
          <h1>{user.name}</h1>
          <p className="ss-muted">{user.email}</p>
        </div>
      </header>

      <h2 className="ss-section-title">Account</h2>
      <div className="ss-card ss-menu">
        <MenuRow icon="edit" label="Edit profile" href="#14" />
        <MenuRow icon="people" label="My friends" href="#09" />
        <MenuRow icon="request" label="Friend requests" href="#10" />
        <MenuRow icon="bell" label="Notifications" href="#11" />
      </div>

      <h2 className="ss-section-title">Suggestions and data</h2>
      <div className="ss-card ss-menu">
        <MenuRow icon="hidden" label="Dismissed suggestions" href="#13" />
        <MenuRow icon="network" label="My network view" href="#12" />
        <MenuRow icon="upload" label="Load data" href="#16" />
        <MenuRow icon="chart" label="Performance" href="#17" />
      </div>

      <button className="ss-button ss-button-danger" onClick={onLogOut}>
        <Icon name="logout" size={20} /> Log out
      </button>
    </div>
  );
}

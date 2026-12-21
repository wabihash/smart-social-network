import React, { useEffect, useState } from 'react';
import { Shell, go } from './components/Layout.jsx';
import { clearCache, preload, stopPreload } from './api.js';
import { SCREENS, loadSavedUser, parseRoute, saveUser } from './lib/helpers.js';
import { LogInScreen, SignUpScreen, WelcomeScreen } from './screens/AuthScreens.jsx';
import SettingsScreen from './screens/SettingsScreen.jsx';
import EditProfileScreen from './screens/EditProfileScreen.jsx';
import HomeScreen from './screens/HomeScreen.jsx';
import SuggestionsScreen from './screens/SuggestionsScreen.jsx';
import SearchScreen from './screens/SearchScreen.jsx';
import WhySuggestedScreen from './screens/WhySuggestedScreen.jsx';
import MutualFriendsScreen from './screens/MutualFriendsScreen.jsx';
import FriendsScreen from './screens/FriendsScreen.jsx';
import RequestsScreen from './screens/RequestsScreen.jsx';
import NotificationsScreen from './screens/NotificationsScreen.jsx';
import NetworkScreen from './screens/NetworkScreen.jsx';
import DismissedScreen from './screens/DismissedScreen.jsx';
import CleaningReportScreen from './screens/CleaningReportScreen.jsx';
import PerformanceScreen from './screens/PerformanceScreen.jsx';

// The app uses the address hash as its router: #01 is Welcome, #14 is Edit
// profile, #07/4 is "why is user 4 suggested". The screen list lives in
// lib/helpers.js (SCREENS) so tests can read it.
export { SCREENS };

function useHash() {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const onChange = () => setHash(window.location.hash);
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);
  return hash;
}

export default function App() {
  const hash = useHash();
  const [user, setUser] = useState(() => loadSavedUser(window.localStorage));
  const [photoVersion, setPhotoVersion] = useState(() => Date.now());
  const { screen, param } = parseRoute(hash, Boolean(user));

  // Keep the address bar in step when a route was redirected.
  useEffect(() => {
    const wanted = param ? `#${screen}/${param}` : `#${screen}`;
    if (window.location.hash !== wanted) window.history.replaceState(null, '', wanted);
    window.scrollTo(0, 0);
  }, [hash, screen, param]);

  function changeUser(next, photoChanged = false) {
    setUser(next);
    saveUser(window.localStorage, next);
    if (photoChanged) setPhotoVersion(Date.now());
  }

  // Load the main screens in the background once someone is logged in.
  const userId = user?.id;
  useEffect(() => { if (userId) preload(userId); }, [userId]);

  function signIn(next) {
    changeUser(next);
    go('04');
  }

  function logOut() {
    stopPreload();
    clearCache();
    changeUser(null);
    go('01');
  }

  if (screen === '01') return <WelcomeScreen />;
  if (screen === '02') return <SignUpScreen onSignedIn={signIn} />;
  if (screen === '03') return <LogInScreen onSignedIn={signIn} />;

  const props = { user, photoVersion };
  const candidateId = param && /^\d+$/.test(param) ? Number(param) : null;
  const pages = {
    '04': () => <HomeScreen {...props} />,
    '05': () => <SuggestionsScreen {...props} />,
    '06': () => <SearchScreen {...props} />,
    '07': () => <WhySuggestedScreen {...props} candidateId={candidateId} />,
    '08': () => <MutualFriendsScreen {...props} candidateId={candidateId} />,
    '09': () => <FriendsScreen {...props} />,
    '10': () => <RequestsScreen {...props} />,
    '11': () => <NotificationsScreen {...props} />,
    '12': () => <NetworkScreen {...props} />,
    '13': () => <DismissedScreen {...props} />,
    '14': () => <EditProfileScreen {...props} onUserChange={changeUser} />,
    '15': () => <SettingsScreen {...props} onLogOut={logOut} />,
    '16': () => <CleaningReportScreen signedIn={Boolean(user)} />,
    '17': () => <PerformanceScreen />,
  };
  // key: a new screen (or a new person on 07/08) starts with fresh state.
  const content = <React.Fragment key={`${screen}/${param || ''}`}>{pages[screen]()}</React.Fragment>;

  return <Shell bar={Boolean(user)} screen={screen} user={user} photoVersion={photoVersion} onLogOut={logOut}>{content}</Shell>;
}

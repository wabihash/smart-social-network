import React, { useEffect, useState } from 'react';
import { Phone, go } from './components/Layout.jsx';
import { SCREENS, loadSavedUser, parseRoute, saveUser } from './lib/helpers.js';
import { LogInScreen, SignUpScreen, WelcomeScreen } from './screens/AuthScreens.jsx';
import SettingsScreen from './screens/SettingsScreen.jsx';
import EditProfileScreen from './screens/EditProfileScreen.jsx';
import LegacyScreens from './screens/LegacyScreens.jsx';
import SearchScreen from './screens/SearchScreen';
import WhySuggestedScreen from './screens/WhySuggestedScreen';
import DismissedScreen from './screens/DismissedScreen';
import NetworkScreen from './screens/NetworkScreen';
import CleaningReportScreen from './screens/CleaningReportScreen';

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

  function signIn(next) {
    changeUser(next);
    go('04');
  }

  function logOut() {
    changeUser(null);
    go('01');
  }

  if (screen === '01') return <WelcomeScreen />;
  if (screen === '02') return <SignUpScreen onSignedIn={signIn} />;
  if (screen === '03') return <LogInScreen onSignedIn={signIn} />;

  let content = null;
  if (['04', '05', '09', '10', '11'].includes(screen)) content = <LegacyScreens screen={screen} />;
  if (screen === '06') content = <SearchScreen />;
  if (screen === '07' || screen === '08') content = <WhySuggestedScreen />;
  if (screen === '12') content = <NetworkScreen />;
  if (screen === '13') content = <DismissedScreen />;
  if (screen === '14') content = <EditProfileScreen user={user} photoVersion={photoVersion} onUserChange={changeUser} />;
  if (screen === '15') content = <SettingsScreen user={user} photoVersion={photoVersion} onLogOut={logOut} />;
  if (screen === '16') content = <CleaningReportScreen />;

  return <Phone bar={Boolean(user)} screen={screen}>{content}</Phone>;
}

import React, { useEffect, useState } from 'react';
import { dismiss, suggestions as loadSuggestions, undoDismiss } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import PersonRow, { AddButton } from '../components/PersonRow.jsx';
import { mutualText } from '../lib/helpers.js';

// Screen 05: People you may know, in the order the API's merge sort gives.
export default function SuggestionsScreen({ user }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState('');
  const [hidden, setHidden] = useState(null);

  function load() {
    return loadSuggestions(user.id, 20).then(r => setItems(r.items)).catch(err => setError(err.message));
  }
  useEffect(() => { load(); }, [user.id]);

  async function hide(person) {
    setError('');
    try {
      await dismiss(user.id, person.id);
      setItems(items.filter(item => item.id !== person.id));
      setHidden(person);
    } catch (err) {
      setError(err.message);
    }
  }

  async function undo() {
    const person = hidden;
    setHidden(null);
    try { await undoDismiss(user.id, person.id); await load(); } catch (err) { setError(err.message); }
  }

  const [top, ...rest] = items || [];
  return (
    <>
      <BackHeader title="People you may know" back="04" />
      <p className="ss-muted ss-lead">Ranked by number of mutual friends</p>
      <Message>{error}</Message>
      {hidden && (
        <div className="ss-toast" role="status">
          {hidden.name} was dismissed. <button onClick={undo}>Undo</button>
        </div>
      )}
      {items === null && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {items && items.length === 0 && (
        <EmptyState icon="people" title="You’re all caught up"
          action={<a className="ss-pill ss-pill-solid" href="#06">Search people</a>}>
          Add more friends and new people you may know will show up here.
        </EmptyState>
      )}
      {top && (
        <div className="ss-top-match">
          <span className="ss-tag">TOP MATCH</span>
          <a href={`#07/${top.id}`} className="ss-top-person">
            <Avatar person={top} size={64} />
            <span><strong>{top.name}</strong><small>{mutualText(top.mutual)}</small></span>
          </a>
          <div className="ss-top-actions">
            <AddButton key={`add-${top.id}`} userId={user.id} personId={top.id} requested={top.requested} label="Add friend" />
            <button className="ss-pill ss-pill-ghost" onClick={() => hide(top)}>Dismiss</button>
          </div>
        </div>
      )}
      {rest.length > 0 && (
        <div className="ss-card ss-list">
          {rest.map((person, index) => (
            <PersonRow key={person.id} person={person} href={`#07/${person.id}`}
              name={<><span className="ss-rank">{index + 2}</span>{person.name}</>}
              subtitle={mutualText(person.mutual)}
              action={<span className="ss-row-buttons">
                <AddButton userId={user.id} personId={person.id} requested={person.requested} />
                <button className="ss-x" aria-label={`Dismiss ${person.name}`} onClick={() => hide(person)}>×</button>
              </span>} />
          ))}
        </div>
      )}
    </>
  );
}

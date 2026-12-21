import React, { useEffect, useState } from 'react';
import { dismissed as loadDismissed, undoDismiss } from '../api.js';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import PersonRow from '../components/PersonRow.jsx';
import { mutualText } from '../lib/helpers.js';

// Screen 13: people hidden from suggestions, with Undo.
export default function DismissedScreen({ user }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    loadDismissed(user.id).then(r => setItems(r.dismissed)).catch(err => setError(err.message));
  }, [user.id]);

  async function undo(person) {
    setError('');
    try {
      await undoDismiss(user.id, person.id);
      setItems(items.filter(item => item.id !== person.id));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <BackHeader title="Dismissed" back="15" />
      <p className="ss-muted ss-lead">People you hid from suggestions</p>
      <Message>{error}</Message>
      {items === null && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {items && items.length === 0 && <EmptyState icon="hidden" title="Nothing hidden">People you dismiss from suggestions show up here, so you can bring them back.</EmptyState>}
      {items && items.length > 0 && (
        <div className="ss-card ss-list">
          {items.map(person => (
            <PersonRow key={person.id} person={person} subtitle={mutualText(person.mutual)}
              action={<button className="ss-pill ss-pill-ghost" onClick={() => undo(person)}>Undo</button>} />
          ))}
        </div>
      )}
      {items && items.length > 0 && <p className="ss-note">Undo puts a person back into your People You May Know list.</p>}
    </>
  );
}

import React, { useEffect, useState } from 'react';
import { search } from '../api.js';
import Icon from '../components/Icons.jsx';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import PersonRow, { AddButton } from '../components/PersonRow.jsx';

function highlight(name, prefix) {
  if (!prefix || !name.toLowerCase().startsWith(prefix.toLowerCase())) return name;
  return <><b className="ss-match">{name.slice(0, prefix.length)}</b>{name.slice(prefix.length)}</>;
}

function relationText(item) {
  if (item.relation === 'you') return 'You';
  if (item.relation === 'friend') return 'Friend';
  if (item.mutual > 0) return `${item.mutual} mutual ${item.mutual === 1 ? 'friend' : 'friends'}`;
  return 'No mutual friends';
}

// Screen 06: search by the start of a name, answered by the Trie in the API.
export default function SearchScreen({ user }) {
  const [prefix, setPrefix] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const text = prefix.trim();
    setError('');
    if (!text) { setResult(null); return; }
    let live = true;
    const timer = setTimeout(() => {
      search(text, user.id).then(r => live && setResult({ ...r, prefix: text })).catch(err => live && setError(err.message));
    }, 150);
    return () => { live = false; clearTimeout(timer); };
  }, [prefix, user.id]);

  return (
    <>
      <BackHeader title="Search people" back="04" />
      <p className="ss-muted ss-lead">Type the start of a name</p>
      <label className="ss-search-box">
        <Icon name="search" size={20} />
        <input autoFocus value={prefix} onChange={e => setPrefix(e.target.value)} placeholder="For example Ab" aria-label="Search people by name" />
      </label>
      <Message>{error}</Message>
      {result && (
        <>
          {result.total > 0 && <p className="ss-count-line">{result.total} {result.total === 1 ? 'name starts' : 'names start'} with ‘{result.prefix}’</p>}
          {result.total === 0 && (
            <EmptyState icon="search" title={`No one named ‘${result.prefix}’ yet`}
              action={<button className="ss-pill ss-pill-ghost" onClick={() => setPrefix('')}>Clear search</button>}>
              Check the spelling, or type just the first letters of a name, for example ‘Ab’.
            </EmptyState>
          )}
          {result.items.length > 0 && (
            <div className="ss-card ss-list">
              {result.items.map(item => (
                <PersonRow key={item.id} person={item} name={highlight(item.name, result.prefix)} subtitle={relationText(item)}
                  href={item.relation === 'none' && item.mutual > 0 ? `#07/${item.id}` : undefined}
                  action={item.relation === 'none' ? <AddButton userId={user.id} personId={item.id} /> : null} />
              ))}
            </div>
          )}
        </>
      )}
    </>
  );
}

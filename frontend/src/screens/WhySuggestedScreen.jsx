import React, { useEffect, useState } from 'react';
import { whySuggested } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import { BackHeader, Message } from '../components/Layout.jsx';
import { AddButton } from '../components/PersonRow.jsx';
import { firstName, mutualText } from '../lib/helpers.js';

export function useWhy(userId, candidateId) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    setData(null);
    setError('');
    if (!candidateId) { setError('Pick someone from your suggestions first.'); return; }
    whySuggested(userId, candidateId).then(setData).catch(err => setError(err.message));
  }, [userId, candidateId]);
  return [data, error];
}

// Screen 07: why this person is suggested, with the path through a friend.
export default function WhySuggestedScreen({ user, candidateId, photoVersion }) {
  const [data, error] = useWhy(user.id, candidateId);
  const person = data?.candidate;
  const shown = data ? data.shared_friends.slice(0, 3) : [];
  const more = data ? data.shared_friends.length - shown.length : 0;
  return (
    <>
      <BackHeader title="" back="history" />
      <Message>{error}</Message>
      {!data && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {data && (
        <>
          <div className="ss-why-head">
            <Avatar person={person} size={96} />
            <h1>{person.name}</h1>
            <p className="ss-muted">{mutualText(data.mutual)} with you</p>
            <AddButton big userId={user.id} personId={person.id} requested={data.requested} label="Add friend" />
          </div>

          <div className="ss-card ss-why-card">
            <h2>Why we suggested {firstName(person.name)}</h2>
            <div className="ss-path">
              <span className="ss-path-node"><Avatar person={user} me size={48} version={photoVersion} /><small>You</small></span>
              <span className="ss-path-line" />
              <span className="ss-path-node"><Avatar person={data.shared_friends[0]} size={48} /><small>{firstName(data.path_names[1])} (friend)</small></span>
              <span className="ss-path-line" />
              <span className="ss-path-node"><Avatar person={person} size={48} /><small>{firstName(person.name)}</small></span>
            </div>
            <p className="ss-muted">{firstName(person.name)} is a friend of your friends, two steps from you. The more friends you share, the higher they rank.</p>
          </div>

          <div className="ss-section-head"><h2>Mutual friends</h2></div>
          <div className="ss-card ss-mutual-strip">
            {shown.map(friend => (
              <span key={friend.id} className="ss-friend-chip"><Avatar person={friend} size={46} /><span>{firstName(friend.name)}</span></span>
            ))}
            <a className="ss-more" href={`#08/${person.id}`}>{more > 0 ? `and ${more} more` : 'See all'}</a>
          </div>
        </>
      )}
    </>
  );
}

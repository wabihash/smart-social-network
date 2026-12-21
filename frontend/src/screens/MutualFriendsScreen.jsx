import React from 'react';
import { BackHeader, Message } from '../components/Layout.jsx';
import PersonRow from '../components/PersonRow.jsx';
import { useWhy } from './WhySuggestedScreen.jsx';

// Screen 08: every friend you share with the suggested person.
export default function MutualFriendsScreen({ user, candidateId }) {
  const [data, error] = useWhy(user.id, candidateId);
  return (
    <>
      <BackHeader title="Mutual friends" back={candidateId ? `07/${candidateId}` : '05'} />
      <Message>{error}</Message>
      {!data && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {data && (
        <>
          <p className="ss-muted ss-lead">{data.mutual} {data.mutual === 1 ? 'friend' : 'friends'} you share with {data.candidate.name}</p>
          <div className="ss-card ss-list">
            {data.shared_friends.map(friend => (
              <PersonRow key={friend.id} person={friend} action={<span className="ss-pill ss-pill-static">Friend</span>} />
            ))}
          </div>
        </>
      )}
    </>
  );
}

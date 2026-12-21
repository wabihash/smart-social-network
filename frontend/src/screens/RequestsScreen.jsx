import React, { useEffect, useState } from 'react';
import { answerFriendRequest, friendRequests } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import { BackHeader, EmptyState, Message } from '../components/Layout.jsx';
import PersonRow from '../components/PersonRow.jsx';
import { mutualText } from '../lib/helpers.js';

// Screen 10: requests I received (from the API's queue, oldest first) and sent.
export default function RequestsScreen({ user }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [done, setDone] = useState('');
  useEffect(() => { friendRequests(user.id).then(setData).catch(err => setError(err.message)); }, [user.id]);

  async function answer(request, status) {
    setError('');
    setDone('');
    try {
      await answerFriendRequest(request.id, status);
      setData({ ...data, received: data.received.filter(item => item.id !== request.id) });
      setDone(status === 'accepted' ? `${request.from.name} is now your friend.` : `Request from ${request.from.name} declined.`);
    } catch (err) {
      setError(err.message);
    }
  }

  const sent = (data?.sent || []).filter(item => item.status === 'pending');
  return (
    <>
      <BackHeader title="Friend requests" back="15" />
      <Message>{error}</Message>
      <Message kind="ok">{done}</Message>
      {!data && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {data && (
        <>
          <div className="ss-section-head"><h2>Received</h2><span className="ss-muted ss-small">{data.received.length}</span></div>
          {data.received.length === 0 && <EmptyState icon="request" title="No new requests">When someone adds you, you can accept them here.</EmptyState>}
          {data.received.map(request => (
            <div className="ss-card ss-request" key={request.id}>
              <div className="ss-request-person">
                <Avatar person={request.from} size={52} />
                <span><strong>{request.from.name}</strong><small>{mutualText(request.mutual)}</small></span>
              </div>
              <div className="ss-request-buttons">
                <button className="ss-pill ss-pill-solid" onClick={() => answer(request, 'accepted')}>Accept</button>
                <button className="ss-pill ss-pill-ghost" onClick={() => answer(request, 'declined')}>Decline</button>
              </div>
            </div>
          ))}

          <div className="ss-section-head"><h2>Sent</h2><span className="ss-muted ss-small">{sent.length}</span></div>
          {sent.length === 0 ? <EmptyState icon="plus" title="Nothing waiting">Requests you send stay here until the other person answers.</EmptyState> : (
            <div className="ss-card ss-list">
              {sent.map(request => (
                <PersonRow key={request.id} person={request.to} action={<span className="ss-pill ss-pill-pending">Pending</span>} />
              ))}
            </div>
          )}
        </>
      )}
    </>
  );
}

import React, { useEffect, useState } from 'react';
import { getNetwork } from '../api.js';
import { BackHeader, Message } from '../components/Layout.jsx';
import { avatarColors, firstName, initials, networkLayout } from '../lib/helpers.js';

const SIZE = 340;

// Screen 12: me in the middle, friends around me, people two steps away
// further out with a dashed outline. Drawn as SVG from the API's Graph data.
export default function NetworkScreen({ user }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => { getNetwork(user.id).then(setData).catch(err => setError(err.message)); }, [user.id]);

  const pos = data ? networkLayout(data, SIZE) : {};
  const friendSet = new Set(data?.friends || []);
  return (
    <>
      <BackHeader title="My network" back="15" />
      <p className="ss-muted ss-lead">Your friends, and the people two steps away</p>
      <Message>{error}</Message>
      {data && (
        <div className="ss-card ss-network">
          <svg viewBox={`0 0 ${SIZE} ${SIZE}`} role="img" aria-label={`${data.friends.length} friends and ${data.candidates.length} people two steps away`}>
            {data.edges.map(edge => pos[edge.a] && pos[edge.b] && (
              <line key={`${edge.a}-${edge.b}`} x1={pos[edge.a].x} y1={pos[edge.a].y} x2={pos[edge.b].x} y2={pos[edge.b].y} className="ss-net-edge" />
            ))}
            {data.nodes.map(node => {
              const p = pos[node.id];
              if (!p) return null;
              const me = node.id === data.user_id;
              const friend = friendSet.has(node.id);
              const colors = avatarColors(node.id);
              const r = me ? 26 : friend ? 20 : 17;
              return (
                <g key={node.id}>
                  <circle cx={p.x} cy={p.y} r={r} fill={me ? '#0d4a3e' : friend ? colors.background : '#ffffff'}
                    stroke={me ? '#0d4a3e' : friend ? colors.color : '#7d8a84'} strokeWidth={friend || me ? 2 : 1.6}
                    strokeDasharray={me || friend ? undefined : '4 3'} />
                  <text x={p.x} y={p.y + 4} textAnchor="middle" className="ss-net-initials" fill={me ? '#fff' : friend ? colors.color : '#5c6a63'}>
                    {me ? 'ME' : initials(node.name)}
                  </text>
                  {!me && <text x={p.x} y={p.y + r + 13} textAnchor="middle" className="ss-net-name">{firstName(node.name)}</text>}
                </g>
              );
            })}
          </svg>
          <div className="ss-legend">
            <span><i className="ss-key ss-key-me" /> You</span>
            <span><i className="ss-key ss-key-friend" /> Friends ({data.friends.length})</span>
            <span><i className="ss-key ss-key-maybe" /> People you may know ({data.candidates.length})</span>
          </div>
        </div>
      )}
    </>
  );
}

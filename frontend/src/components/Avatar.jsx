import React, { useEffect, useState } from 'react';
import { photoUrl } from '../api.js';
import { avatarColors, initials } from '../lib/helpers.js';

// A round avatar. Shows the person's photo from the API when they have one,
// and coloured initials otherwise. "me" draws the dark green ME circle.
export default function Avatar({ person, size = 44, me = false, version = 0 }) {
  const [failed, setFailed] = useState(false);
  useEffect(() => setFailed(false), [person?.id, person?.has_photo, version]);
  const style = { width: size, height: size, fontSize: Math.round(size * 0.34) };
  const showPhoto = person?.has_photo && !failed;
  if (showPhoto) {
    return (
      <span className="ss-avatar" style={style}>
        <img src={photoUrl(person.id, version)} alt={person.name} onError={() => setFailed(true)} />
      </span>
    );
  }
  if (me) {
    return <span className="ss-avatar ss-avatar-me" style={style} aria-label={person?.name || 'Me'}>ME</span>;
  }
  const colors = avatarColors(person?.id);
  return (
    <span className="ss-avatar" style={{ ...style, ...colors }} aria-label={person?.name}>
      {initials(person?.name)}
    </span>
  );
}

import React, { useEffect, useRef, useState } from 'react';
import { deletePhoto, getUser, isGmail, updateProfile, uploadPhoto } from '../api.js';
import Avatar from '../components/Avatar.jsx';
import Icon from '../components/Icons.jsx';
import { BackHeader, Message } from '../components/Layout.jsx';

const BIO_LIMIT = 300;

// Shrink any picked image to a 256 x 256 JPEG (centre crop) so it stays far
// below the 300 KB limit the database allows.
function imageToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error('Could not read that file.'));
    reader.onload = () => {
      const img = new Image();
      img.onerror = () => reject(new Error('That file is not a picture we can read.'));
      img.onload = () => {
        const side = Math.min(img.width, img.height);
        const canvas = document.createElement('canvas');
        canvas.width = 256;
        canvas.height = 256;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, 256, 256);
        ctx.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, 256, 256);
        resolve(canvas.toDataURL('image/jpeg', 0.85));
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  });
}

// Screen 14: edit profile, with change photo.
export default function EditProfileScreen({ user, photoVersion, onUserChange }) {
  const [name, setName] = useState(user.name || '');
  const [bio, setBio] = useState(user.bio || '');
  const [email, setEmail] = useState(user.email || '');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const fileInput = useRef(null);

  // Load the latest saved values from the database once.
  useEffect(() => {
    let live = true;
    getUser(user.id).then(fresh => {
      if (!live) return;
      setName(fresh.name || '');
      setBio(fresh.bio || '');
      setEmail(fresh.email || '');
      onUserChange(fresh);
    }).catch(() => {});
    return () => { live = false; };
  }, [user.id]);

  async function save(event) {
    event.preventDefault();
    setError('');
    setNotice('');
    if (!name.trim()) return setError('Full name cannot be empty.');
    if (bio.length > BIO_LIMIT) return setError(`Short bio can be at most ${BIO_LIMIT} characters.`);
    const emailChanged = email.trim().toLowerCase() !== (user.email || '').toLowerCase();
    if (emailChanged && !isGmail(email.trim())) return setError('Use a Gmail address, like you@gmail.com.');
    setBusy(true);
    try {
      const saved = await updateProfile(user.id, { name: name.trim(), bio, email: email.trim() });
      onUserChange(saved);
      setNotice('Saved.');
    } catch (err) {
      setError(err.status === 409 ? 'That email already has an account.' : err.message);
    } finally {
      setBusy(false);
    }
  }

  async function pickPhoto(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    setError('');
    setNotice('');
    setBusy(true);
    try {
      const dataUrl = await imageToDataUrl(file);
      await uploadPhoto(user.id, dataUrl);
      onUserChange({ ...user, has_photo: true }, true);
      setNotice('Photo updated.');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function removePhoto() {
    setError('');
    setNotice('');
    setBusy(true);
    try {
      await deletePhoto(user.id);
      onUserChange({ ...user, has_photo: false }, true);
      setNotice('Photo removed.');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <BackHeader title="Edit profile" back="15" />
      <div className="ss-edit-photo">
        <Avatar person={user} me size={112} version={photoVersion} />
        <input ref={fileInput} type="file" accept="image/png,image/jpeg" hidden onChange={pickPhoto} />
        <div className="ss-photo-actions">
          <button className="ss-pill" onClick={() => fileInput.current?.click()} disabled={busy}>
            <Icon name="camera" size={18} /> Change photo
          </button>
          {user.has_photo && <button className="ss-link-button" onClick={removePhoto} disabled={busy}>Remove photo</button>}
        </div>
      </div>
      <form className="ss-form" onSubmit={save} noValidate>
        <label>Full name
          <input value={name} onChange={e => setName(e.target.value)} autoComplete="name" />
        </label>
        <label>Short bio
          <textarea value={bio} onChange={e => setBio(e.target.value)} rows={3} placeholder="A line about you" />
          <small className={`ss-count ${bio.length > BIO_LIMIT ? 'over' : ''}`}>{bio.length}/{BIO_LIMIT}</small>
        </label>
        <label>Email
          <input type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" />
        </label>
        <Message>{error}</Message>
        <Message kind="ok">{notice}</Message>
        <button className="ss-button ss-button-primary" type="submit" disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button>
      </form>
    </>
  );
}

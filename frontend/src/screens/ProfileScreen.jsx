import React, { useEffect, useState } from "react";
import { getUser, updateUser } from "../api";

export default function ProfileScreen() {
  const [userId, setUserId] = useState(1);
  const [profile, setProfile] = useState(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState(false);

  async function load(id) {
    setLoading(true);
    setError(null);
    setSaved(false);
    try {
      const data = await getUser(id);
      setProfile(data);
      setName(data.name || "");
    } catch (e) {
      setError("Could not load profile");
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(userId);
  }, []);

  async function save() {
    setSaving(true);
    setError(null);
    setSaved(false);
    try {
      const updated = await updateUser(userId, name);
      setProfile(updated);
      setName(updated.name || "");
      setSaved(true);
    } catch (e) {
      setError("Could not save profile");
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <div className="page-heading">
        <span className="eyebrow">YOUR ACCOUNT</span>
        <h1>Profile &amp; settings</h1>
        <p>View your details and update your name.</p>
      </div>

      <div className="form-stack" style={{ maxWidth: 400, marginBottom: 24 }}>
        <label>
          User id
          <input
            type="number"
            value={userId}
            onChange={(e) => setUserId(Number(e.target.value))}
          />
        </label>
        <button className="button primary" onClick={() => load(userId)} disabled={loading}>
          {loading ? "Loading…" : "Load profile"}
        </button>
      </div>

      {error && <p className="muted">{error}</p>}

      {profile && (
        <>
          <div className="section-heading">
            <div>
              <span className="eyebrow">PROFILE</span>
              <h2>Your details</h2>
            </div>
          </div>
          <div className="discover-list">
            <article className="person-card">
              <div className="person-summary">
                <span className="person-copy">
                  <strong>{profile.name}</strong>
                  <span>User id {profile.id}</span>
                </span>
              </div>
            </article>
          </div>

          <div className="section-heading" style={{ marginTop: 24 }}>
            <div>
              <span className="eyebrow">SETTINGS</span>
              <h2>Edit your name</h2>
            </div>
          </div>
          <div className="form-stack" style={{ maxWidth: 400 }}>
            <label>
              Name
              <input
                value={name}
                onChange={(e) => { setName(e.target.value); setSaved(false); }}
                placeholder="Your name"
              />
            </label>
            <button className="button primary" onClick={save} disabled={saving}>
              {saving ? "Saving…" : "Save changes"}
            </button>
            {saved && <p className="muted">Saved.</p>}
          </div>
        </>
      )}
    </>
  );
}
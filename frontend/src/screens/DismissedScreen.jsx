import React, { useEffect, useState } from "react";
import { dismissed } from "../api";

export default function DismissedScreen() {
  const [userId, setUserId] = useState(1);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await dismissed(userId);
      setData(result);
    } catch (e) {
      setError("Could not load dismissed suggestions");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <>
      <div className="page-heading">
        <span className="eyebrow">HIDDEN SUGGESTIONS</span>
        <h1>Dismissed suggestions</h1>
        <p>People you dismissed will not appear in your suggestions.</p>
      </div>

      <div className="form-stack" style={{ maxWidth: 400, marginBottom: 24 }}>
        <label>
          Your user id
          <input
            type="number"
            value={userId}
            onChange={(e) => setUserId(Number(e.target.value))}
          />
        </label>
        <button className="button primary" onClick={load} disabled={loading}>
          {loading ? "Loading…" : "Show dismissed"}
        </button>
      </div>

      {error && <p className="muted">{error}</p>}

      {data && (
        <>
          <div className="section-heading">
            <div>
              <span className="eyebrow">DISMISSED</span>
              <h2>People you dismissed</h2>
            </div>
          </div>
          {Array.isArray(data.dismissed) && data.dismissed.length > 0 ? (
            <div className="discover-list">
              {data.dismissed.map((p) => (
                <article className="person-card" key={p.id}>
                  <div className="person-summary">
                    <span className="person-copy">
                      <strong>{p.name}</strong>
                    </span>
                  </div>
                </article>
              ))}
            </div>
          ) : (
            <p className="muted">No dismissed suggestions.</p>
          )}
        </>
      )}
    </>
  );
}
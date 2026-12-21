import React, { useEffect, useState } from "react";
import { whySuggested } from "../api";

export default function WhySuggestedScreen() {
  const [userId, setUserId] = useState(1);
  const [candidateId, setCandidateId] = useState(4);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await whySuggested(userId, candidateId);
      setData(result);
    } catch (e) {
      setError("Could not load why-suggested");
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
        <span className="eyebrow">WHY THIS PERSON</span>
        <h1>Why suggested</h1>
        <p>The connection path and the friends you share.</p>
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
        <label>
          Suggested user id
          <input
            type="number"
            value={candidateId}
            onChange={(e) => setCandidateId(Number(e.target.value))}
          />
        </label>
        <button className="button primary" onClick={load} disabled={loading}>
          {loading ? "Loading…" : "Show why"}
        </button>
      </div>

      {error && <p className="muted">{error}</p>}

      {data && (
        <>
          <div className="section-heading">
            <div>
              <span className="eyebrow">THE PATH</span>
              <h2>How you are connected</h2>
            </div>
          </div>
          <p className="muted">
            {Array.isArray(data.path_names) && data.path_names.length > 0
              ? data.path_names.join(" → ")
              : "No path returned"}
          </p>

          <div className="section-heading" style={{ marginTop: 24 }}>
            <div>
              <span className="eyebrow">MUTUAL FRIENDS</span>
              <h2>Friends you share</h2>
            </div>
          </div>
          {Array.isArray(data.shared_friends) && data.shared_friends.length > 0 ? (
            <div className="discover-list">
              {data.shared_friends.map((f) => (
                <article className="person-card" key={f.id}>
                  <div className="person-summary">
                    <span className="person-copy">
                      <strong>{f.name}</strong>
                    </span>
                  </div>
                </article>
              ))}
            </div>
          ) : (
            <p className="muted">No shared friends.</p>
          )}
        </>
      )}
    </>
  );
}
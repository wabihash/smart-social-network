import React, { useState } from "react";
import { search } from "../api";

function highlight(name, prefix) {
  if (!prefix) return name;
  const lowerName = name.toLowerCase();
  const lowerPrefix = prefix.toLowerCase();
  if (!lowerName.startsWith(lowerPrefix)) return name;
  return (
    <>
      <mark>{name.slice(0, prefix.length)}</mark>
      {name.slice(prefix.length)}
    </>
  );
}

export default function SearchScreen() {
  const [prefix, setPrefix] = useState("");
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function onChange(value) {
    setPrefix(value);
    setError(null);
    if (!value) {
      setMatches([]);
      return;
    }
    setLoading(true);
    try {
      const data = await search(value);
      setMatches(data.matches || []);
    } catch (e) {
      setError("Search failed");
      setMatches([]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <div className="page-heading">
        <span className="eyebrow">FIND SOMEONE</span>
        <h1>Search</h1>
        <p>Type a name prefix to see matching people.</p>
      </div>
      <label className="search-box">
        <span>Find</span>
        <input
          value={prefix}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Type a name..."
          aria-label="Search people by name"
        />
      </label>
      {loading && <p className="muted">Searching…</p>}
      {error && <p className="muted">{error}</p>}
      <div className="discover-list">
        {matches.map((m) => (
          <article className="person-card" key={m.id}>
            <div className="person-summary">
              <span className="person-copy">
                <strong>{highlight(m.name, prefix)}</strong>
              </span>
            </div>
          </article>
        ))}
      </div>
      {prefix && !loading && !error && matches.length === 0 && (
        <p className="muted">No results for "{prefix}"</p>
      )}
    </>
  );
}
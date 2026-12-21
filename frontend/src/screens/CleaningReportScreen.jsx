import React, { useEffect, useState } from "react";
import { getCleaningReport } from "../api";

function ReportSection({ title, report }) {
  return (
    <>
      <div className="section-heading">
        <div>
          <span className="eyebrow">{title.toUpperCase()}</span>
          <h2>{title}</h2>
        </div>
      </div>
      <p className="muted">
        Loaded {report.loaded} row{report.loaded === 1 ? "" : "s"}, skipped {report.skipped.length}.
      </p>
      {report.skipped.length > 0 ? (
        <div className="discover-list">
          {report.skipped.map((item, i) => (
            <article className="person-card" key={`${item.row_id}-${i}`}>
              <div className="person-summary">
                <span className="person-copy">
                  <strong>Row {item.row_id}</strong>
                  <span>{item.reason}</span>
                </span>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <p className="muted">No rows skipped.</p>
      )}
    </>
  );
}

export default function CleaningReportScreen() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const result = await getCleaningReport();
      setData(result);
    } catch (e) {
      setError("Could not load cleaning report");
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
        <span className="eyebrow">DATA QUALITY</span>
        <h1>Cleaning report</h1>
        <p>Rows skipped from the dirty tables by the loader's cleaning rules.</p>
      </div>

      <button className="button primary" onClick={load} disabled={loading}>
        {loading ? "Loading…" : "Reload report"}
      </button>

      {error && <p className="muted">{error}</p>}

      {data && (
        <>
          <div style={{ marginTop: 24 }}>
            <ReportSection title="Users" report={data.users} />
          </div>
          <div style={{ marginTop: 24 }}>
            <ReportSection title="Friendships" report={data.friendships} />
          </div>
        </>
      )}
    </>
  );
}
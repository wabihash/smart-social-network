import React, { useEffect, useState } from 'react';
import { getCleaningReport } from '../api.js';
import Icon from '../components/Icons.jsx';
import { BackHeader, Message } from '../components/Layout.jsx';
import { REPORT_LINES } from '../lib/helpers.js';

// Screen 16: the dirty tables read live from the database and what the
// loader's cleaning rules removed. There is no file upload.
export default function CleaningReportScreen({ signedIn }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [open, setOpen] = useState(null);
  useEffect(() => { getCleaningReport().then(setData).catch(err => setError(err.message)); }, []);

  const s = data?.summary;
  return (
    <>
      <BackHeader title="Load data" back={signedIn ? '15' : '01'} />
      <p className="ss-muted ss-lead">Our loader tested on a deliberately messy copy of the data in Neon.</p>
      <Message>{error}</Message>
      {!data && !error && <p className="ss-muted ss-loading">Loading…</p>}
      {data && (
        <>
          {[['dirty_users', s.user_rows, s.users_loaded], ['dirty_friendships', s.friendship_rows, s.friendships_loaded]].map(([name, rows, loaded]) => (
            <div className="ss-card ss-file" key={name}>
              <span className="ss-row-icon"><Icon name="upload" size={20} /></span>
              <span className="ss-row-label">{name}<small>{rows} rows read, {loaded} kept</small></span>
              <span className="ss-pill ss-pill-static">Loaded</span>
            </div>
          ))}

          <h2 className="ss-section-title">Cleaning report</h2>
          <div className="ss-card ss-menu">
            {REPORT_LINES.map(line => {
              const skipped = data[line.table].skipped.filter(row => row.reason.toLowerCase().includes(line.match));
              return (
                <div key={line.key}>
                  <button className="ss-menu-row" onClick={() => setOpen(open === line.key ? null : line.key)} aria-expanded={open === line.key}>
                    <span className="ss-row-label">{line.label}</span>
                    <span className="ss-removed">{s[line.key]} removed</span>
                    <Icon name="chevron" size={18} />
                  </button>
                  {open === line.key && (
                    <ul className="ss-skipped">
                      {skipped.length === 0 ? <li>None</li> : skipped.map((row, i) => <li key={i}>Row {row.row_id}: {row.reason}</li>)}
                    </ul>
                  )}
                </div>
              );
            })}
          </div>
          <a className="ss-button ss-button-primary ss-build" href="#04">Go to the app</a>
        </>
      )}
    </>
  );
}

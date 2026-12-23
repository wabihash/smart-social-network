import React, { useState } from 'react';
import { runBenchmark, runFriendsBenchmark } from '../api.js';
import { BackHeader, Message } from '../components/Layout.jsx';
import { BENCH_LABELS, formatMs, growth } from '../lib/helpers.js';

const count = n => n.toLocaleString('en-US');

function OperationCard({ op, sizes, unit = 'users' }) {
  const max = Math.max(...op.times_ms, 0.0001);
  const g = growth(sizes, op.times_ms);
  return (
    <div className="ss-card ss-bench">
      <div className="ss-bench-head">
        <strong>{BENCH_LABELS[op.name] || op.name}</strong>
        <span className="ss-bigo">{op.big_o}</span>
      </div>
      <div className="ss-bench-bars">
        {sizes.map((n, i) => (
          <div className="ss-bench-row" key={n} title={`${count(n)} ${unit}: ${op.times_ms[i]} ms`}>
            <span className="ss-bench-n">{count(n)}</span>
            <span className="ss-bench-track">
              <span className="ss-bench-bar" style={{ width: `${Math.max(1.5, (op.times_ms[i] / max) * 100)}%` }} />
            </span>
            <span className="ss-bench-ms">{formatMs(op.times_ms[i])}</span>
          </div>
        ))}
      </div>
      {g.time !== null && (
        <p className="ss-bench-growth">{g.size}× more {unit} → {g.time < 10 ? g.time.toFixed(1) : Math.round(g.time)}× the time</p>
      )}
    </div>
  );
}

// The second test: the number of users stays the same, the friends grow.
function FriendsTest() {
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function run() {
    setBusy(true);
    setError('');
    try { setData(await runFriendsBenchmark()); } catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  return (
    <section className="ss-friends-test">
      <h2>What if people have more friends?</h2>
      <p className="ss-muted ss-lead">The same 10,000 users every time, with about 10, 50 and 100 friends each. Median of 3 runs. It takes a few seconds.</p>
      <button className="ss-button ss-button-primary" onClick={run} disabled={busy}>{busy ? 'Running…' : data ? 'Run friends test again' : 'Run friends test'}</button>
      <Message>{error}</Message>
      {data && (
        <>
          <div className="ss-section-head"><h2>Results (friends per user)</h2></div>
          {data.operations.map(op => <OperationCard key={op.name} op={op} sizes={data.friends} unit="friends" />)}
          <p className="ss-note">With more friends there are more friends of friends to visit, compare and sort, so BFS, mutual friends, merge sort and the full recommendation grow. The time depends on how many friends people have, not only on how many users there are.</p>
        </>
      )}
    </section>
  );
}

// Screen 17: Phase 3 experimental evaluation. The API times each algorithm
// on random networks of several sizes (in memory, no database).
export default function PerformanceScreen() {
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [table, setTable] = useState(false);

  async function run() {
    setBusy(true);
    setError('');
    try { setData(await runBenchmark()); } catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  return (
    <>
      <BackHeader title="Performance" back="15" />
      <p className="ss-muted ss-lead">Each algorithm timed on random networks of different sizes, about 10 friends per user. Median of 3 runs.</p>
      <button className="ss-button ss-button-primary" onClick={run} disabled={busy}>{busy ? 'Running…' : data ? 'Run again' : 'Run benchmark'}</button>
      <Message>{error}</Message>
      {data && (
        <>
          <div className="ss-section-head">
            <h2>Results (users)</h2>
            <button className="ss-link-button ss-green" onClick={() => setTable(!table)}>{table ? 'Show as bars' : 'Show as table'}</button>
          </div>
          {table ? (
            <div className="ss-card ss-bench-table-wrap">
              <table className="ss-bench-table">
                <thead><tr><th>Operation</th>{data.sizes.map(n => <th key={n}>{count(n)}</th>)}</tr></thead>
                <tbody>
                  {data.operations.map(op => (
                    <tr key={op.name}><td>{BENCH_LABELS[op.name] || op.name}<small>{op.big_o}</small></td>{op.times_ms.map((t, i) => <td key={i}>{t.toFixed(3)}</td>)}</tr>
                  ))}
                </tbody>
              </table>
              <p className="ss-note">Times in milliseconds.</p>
            </div>
          ) : data.operations.map(op => <OperationCard key={op.name} op={op} sizes={data.sizes} />)}
          <p className="ss-note">Building the graph and the trie touch every user, so they grow with the network. BFS, mutual friends and the full recommendation only visit one user's friends and friends of friends (about 10 friends each here), so they stay small at every size.</p>
          <p className="ss-note">These are the algorithms alone, in memory. A click in the app also waits for the database in Neon, which takes far longer than the algorithms themselves.</p>
        </>
      )}
      <FriendsTest />
    </>
  );
}

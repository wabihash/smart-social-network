import React, { useState } from 'react';
import { runBenchmark, runFriendsBenchmark } from '../api.js';
import { BackHeader, Message } from '../components/Layout.jsx';
import { BENCH_LABELS, VERDICT_LABELS, compareGrowth, formatMs, formatTimes, growth, theoryTimes } from '../lib/helpers.js';

const count = n => n.toLocaleString('en-US');

function Verdict({ value }) {
  return <span className={`ss-verdict ss-verdict-${value}`}>{VERDICT_LABELS[value]}</span>;
}

// How to read the comparison, and which user the test timed: BFS, mutual
// friends and merge sort depend on that user's friends and candidates.
function TheoryNote({ data, sizes, unit }) {
  if (!data.timed_user) return null;
  return (
    <>
      <p className="ss-note"><strong>Theory</strong> puts the real numbers of each network into the Big-O formula and shows how the steps grow. Its bars start from the first measured time and then grow like those steps. <strong>Measured</strong> is the real time. They agree when they are at most 2 times apart, because times change on every run, most of all the very small ones.</p>
      <p className="ss-note">Every test times the same person, user 1: {data.timed_user.map((u, i) => `${count(u.friends)} friends and ${count(u.candidates)} candidates at ${count(sizes[i])} ${unit}`).join('; ')}.</p>
    </>
  );
}

function OperationCard({ op, sizes, unit = 'users' }) {
  const theory = theoryTimes(op);
  const max = Math.max(...op.times_ms, ...(theory || []), 0.0001);
  const width = ms => ({ width: `${Math.max(0.5, (ms / max) * 100)}%` });
  const g = growth(sizes, op.times_ms);
  const c = compareGrowth(sizes, op);
  return (
    <div className="ss-card ss-bench">
      <div className="ss-bench-head">
        <strong>{BENCH_LABELS[op.name] || op.name}</strong>
        <span className="ss-bigo">{op.big_o}</span>
      </div>
      <div className="ss-bench-bars">
        {sizes.map((n, i) => (
          <div className="ss-bench-row" key={n} title={`${count(n)} ${unit}: measured ${formatMs(op.times_ms[i])}${theory ? `, theory ${formatMs(theory[i])}` : ''}`}>
            <span className="ss-bench-n">{count(n)}</span>
            <span className="ss-bench-track">
              {theory && <span className="ss-bench-bar ss-bar-theory" style={width(theory[i])} />}
              <span className="ss-bench-bar" style={width(op.times_ms[i])} />
            </span>
            <span className="ss-bench-ms">
              {theory && <span>{formatMs(theory[i])}</span>}
              <span>{formatMs(op.times_ms[i])}</span>
            </span>
          </div>
        ))}
      </div>
      {c ? (
        <div className="ss-compare">
          <span>{g.size}× more {unit}:</span>
          <span><i className="ss-key ss-bar-theory" />Theory <strong>{formatTimes(c.theory)}</strong></span>
          <span><i className="ss-key" />Measured <strong>{formatTimes(c.measured)}</strong></span>
          <Verdict value={c.verdict} />
        </div>
      ) : g.time !== null && (
        <p className="ss-bench-growth">{g.size}× more {unit} → {formatTimes(g.time)} the time</p>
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
          <TheoryNote data={data} sizes={data.friends} unit="friends each" />
          <p className="ss-note">O(C · d²) is the worst case of mutual counting, when a candidate shares every friend. Here candidates share very few, so the theory counts C · d checks plus a very small sort.</p>
          <p className="ss-note">The full recommendation is often close to the limit, so its result can change between runs. The theory counts every step as equal, but in practice one mutual-friend check is faster than one step of BFS or merge sort.</p>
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
                <thead><tr><th>Operation</th>{data.sizes.map(n => <th key={n}>{count(n)}</th>)}<th>Theory</th><th>Measured</th><th>Result</th></tr></thead>
                <tbody>
                  {data.operations.map(op => {
                    const c = compareGrowth(data.sizes, op);
                    return (
                    <tr key={op.name}><td>{BENCH_LABELS[op.name] || op.name}<small>{op.big_o}</small></td>{op.times_ms.map((t, i) => <td key={i}>{t.toFixed(3)}</td>)}<td>{c ? formatTimes(c.theory) : '–'}</td><td>{c ? formatTimes(c.measured) : '–'}</td><td>{c ? <Verdict value={c.verdict} /> : '–'}</td></tr>
                    );
                  })}
                </tbody>
              </table>
              <p className="ss-note">Times in milliseconds. Theory and Measured: growth from the smallest network to the biggest.</p>
            </div>
          ) : data.operations.map(op => <OperationCard key={op.name} op={op} sizes={data.sizes} />)}
          <TheoryNote data={data} sizes={data.sizes} unit="users" />
          <p className="ss-note">Building the graph can grow faster than the theory. The likely reason is memory: a big graph no longer fits in the processor's fast cache, and Big-O does not count that. Trie search follows R, not the worst case R², because the test names come out already in order.</p>
          <p className="ss-note">Building the graph and the trie touch every user, so they grow with the network. BFS, mutual friends and the full recommendation only visit one user's friends and friends of friends (about 10 friends each here), so they stay small at every size.</p>
          <p className="ss-note">These are the algorithms alone, in memory. A click in the app also waits for the database in Neon, which takes far longer than the algorithms themselves.</p>
        </>
      )}
      <FriendsTest />
    </>
  );
}

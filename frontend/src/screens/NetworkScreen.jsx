import React, { useEffect, useRef, useState } from "react";
import { getNetwork } from "../api";

const WIDTH = 800;
const HEIGHT = 500;

// Simple force-free layout: center user at middle, friends on an inner ring,
// everyone else on an outer ring. Deterministic, no library needed.
function layout(nodes, edges, centerId) {
  const positions = {};
  const friends = new Set();
  for (const e of edges) {
    if (e.a === centerId) friends.add(e.b);
    if (e.b === centerId) friends.add(e.a);
  }
  const cx = WIDTH / 2;
  const cy = HEIGHT / 2;
  positions[centerId] = { x: cx, y: cy };

  const inner = nodes.filter((n) => friends.has(n.id));
  const outer = nodes.filter((n) => n.id !== centerId && !friends.has(n.id));

  inner.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / Math.max(inner.length, 1) - Math.PI / 2;
    positions[n.id] = { x: cx + 140 * Math.cos(angle), y: cy + 140 * Math.sin(angle) };
  });
  outer.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / Math.max(outer.length, 1) - Math.PI / 2;
    positions[n.id] = { x: cx + 240 * Math.cos(angle), y: cy + 240 * Math.sin(angle) };
  });
  return positions;
}

export default function NetworkScreen() {
  const [userId, setUserId] = useState(1);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const canvasRef = useRef(null);

  async function load(id) {
    setLoading(true);
    setError(null);
    try {
      const result = await getNetwork(id);
      setData(result);
    } catch (e) {
      setError("Could not load network");
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(userId);
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !data) return;
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, WIDTH, HEIGHT);

    const pos = layout(data.nodes, data.edges, data.user_id);

    // Draw edges
    ctx.strokeStyle = "#c8c8c8";
    ctx.lineWidth = 1.5;
    for (const e of data.edges) {
      const pa = pos[e.a];
      const pb = pos[e.b];
      if (!pa || !pb) continue;
      ctx.beginPath();
      ctx.moveTo(pa.x, pa.y);
      ctx.lineTo(pb.x, pb.y);
      ctx.stroke();
    }

    // Draw nodes
    const nameById = {};
    for (const n of data.nodes) nameById[n.id] = n.name;

    for (const n of data.nodes) {
      const p = pos[n.id];
      if (!p) continue;
      const isCenter = n.id === data.user_id;
      ctx.beginPath();
      ctx.arc(p.x, p.y, isCenter ? 14 : 9, 0, 2 * Math.PI);
      ctx.fillStyle = isCenter ? "#2b6cb0" : "#4a5568";
      ctx.fill();
      ctx.fillStyle = "#222";
      ctx.font = isCenter ? "bold 13px sans-serif" : "11px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(n.name, p.x, p.y + (isCenter ? 30 : 24));
    }
  }, [data]);

  return (
    <>
      <div className="page-heading">
        <span className="eyebrow">YOUR NETWORK</span>
        <h1>My network</h1>
        <p>You, your friends, and people two steps away.</p>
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
          {loading ? "Loading…" : "Load network"}
        </button>
      </div>

      {error && <p className="muted">{error}</p>}

      {data && (
        <>
          <canvas
            ref={canvasRef}
            width={WIDTH}
            height={HEIGHT}
            style={{ border: "1px solid #e2e8f0", borderRadius: 8, maxWidth: "100%" }}
          />
          <p className="muted">
            {data.nodes.length} people, {data.edges.length} friendships
          </p>
        </>
      )}
    </>
  );
}
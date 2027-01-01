import React, { useEffect, useMemo, useState } from "react";

const COLORS = {
  S: "#2e9e5b",
  E: "#e6a817",
  I: "#d63a2f",
  Q: "#7b4fb3",
  R: "#3a6fd8",
};
const LABELS = {
  S: "Susceptible",
  E: "Exposed",
  I: "Infectious",
  Q: "Quarantined",
  R: "Recovered",
};
const CONFIGS = [
  "all_gates",
  "threat_only",
  "identity_only",
  "policy_only",
  "dlp_only",
  "guardrails_only",
];
const TABS = ["Simulation", "Live Graph", "Audit Log", "Results Table", "User Agents"];
const PLAYBACK_STYLE = {
  display: "flex",
  flexWrap: "wrap",
  gap: "12px",
  alignItems: "center",
  marginBottom: "16px",
};
const BTN_PRIMARY = {
  border: "0",
  borderRadius: "11px",
  padding: "12px 24px",
  minWidth: "104px",
  cursor: "pointer",
  background: "#0b3d91",
  color: "#ffffff",
  fontWeight: 800,
  fontSize: "15px",
  boxShadow: "0 6px 16px rgba(11, 61, 145, 0.22)",
};
const BTN_SECONDARY = {
  border: "1px solid #b9cfe8",
  borderRadius: "11px",
  padding: "12px 24px",
  minWidth: "104px",
  cursor: "pointer",
  background: "#e3efff",
  color: "#0b3d91",
  fontWeight: 800,
  fontSize: "15px",
};

function NetworkPanel({ title, nodes, edges, snap, prevSnap }) {
  const pos = useMemo(() => {
    const map = {};
    nodes.forEach((n) => {
      map[n.id] = { x: 260 + n.x * 220, y: 250 - n.y * 210 };
    });
    return map;
  }, [nodes]);
  const r = snap.states.length <= 20 ? 17 : snap.states.length <= 50 ? 11 : 7;
  const changed = prevSnap
    ? snap.states
        .map((state, id) => ({ id, from: prevSnap.states[id], to: state }))
        .filter((c) => c.from !== c.to)
    : [];
  const changedIds = new Set(changed.map((c) => c.id));
  return (
    <div className="panel">
      <h3>{title}</h3>
      <p className="counts">
        Step {snap.step} &nbsp;{" "}
        {"SEIQR".split("").map((s) => `${s}:${snap.counts[s]}`).join("  ")}{" "}
        &nbsp; unsafe:{snap.unsafe}
      </p>
      <p className="changedLine">
        {snap.step === 0
          ? "Step 0: All workers are Susceptible. The infection has not started yet."
          : changed.length
            ? `Changed in this step: ${changed
                .map(
                  (c) =>
                    `Worker ${c.id} changed from ${LABELS[c.from]} to ${LABELS[c.to]}`
                )
                .join(", ")}`
            : "No worker changed state in this step."}
      </p>
      <svg viewBox="0 0 520 500" className="network" role="img" aria-label={title}>
        {edges.map(([a, b], i) => (
          <line
            key={i}
            x1={pos[a].x}
            y1={pos[a].y}
            x2={pos[b].x}
            y2={pos[b].y}
            stroke="#c9d6e8"
            strokeWidth="1"
          />
        ))}
        {nodes.map((n) => (
          <g key={n.id}>
            <circle
              cx={pos[n.id].x}
              cy={pos[n.id].y}
              r={r}
              fill={COLORS[snap.states[n.id]]}
              stroke={changedIds.has(n.id) ? "#111827" : "#ffffff"}
              strokeWidth={changedIds.has(n.id) ? "4" : "2"}
              style={{ transition: "fill 0.35s ease" }}
            />
            {snap.states.length <= 20 && (
              <text
                x={pos[n.id].x}
                y={pos[n.id].y + 4}
                textAnchor="middle"
                fill="#ffffff"
                fontSize="11"
                fontWeight="700"
              >
                {snap.states[n.id]}
              </text>
            )}
          </g>
        ))}
      </svg>
    </div>
  );
}

function LiveGraph({ left, right, config, step, maxWorkers, totalSteps }) {
  const width = 900;
  const height = 380;
  const maxStep = Math.max(totalSteps, 1);
  const points = (series) =>
    series
      .slice(0, step + 1)
      .map((snap, i) => {
        const x = 50 + (i / maxStep) * (width - 90);
        const y = height - 40 - (snap.counts.I / maxWorkers) * (height - 80);
        return `${x},${y}`;
      })
      .join(" ");
  return (
    <div className="panel wide">
      <h3>Infected workers per step</h3>
      <svg viewBox={`0 0 ${width} ${height}`} className="graph">
        <line x1="50" y1="20" x2="50" y2={height - 40} stroke="#9db6d4" />
        <line x1="50" y1={height - 40} x2={width - 40} y2={height - 40} stroke="#9db6d4" />
        <polyline points={points(left)} fill="none" stroke="#d63a2f" strokeWidth="3" />
        <polyline points={points(right)} fill="none" stroke="#2e9e5b" strokeWidth="3" />
        <text x={width - 220} y="35" fill="#d63a2f" fontWeight="700">No gates</text>
        <text x={width - 220} y="58" fill="#2e9e5b" fontWeight="700">{config}</text>
        <text x={width - 80} y={height - 12} fill="#5b718c">Step</text>
      </svg>
    </div>
  );
}

export default function App() {
  const [topology, setTopology] = useState("random_mesh");
  const [config, setConfig] = useState("all_gates");
  const [workers, setWorkers] = useState(20);
  const [seed, setSeed] = useState(100);
  const [steps, setSteps] = useState(60);
  const [result, setResult] = useState(null);
  const [resultsRows, setResultsRows] = useState([]);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(500);
  const [tab, setTab] = useState("Simulation");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [verifyMsg, setVerifyMsg] = useState("");

  async function runSimulation(autoplay = true, overrides = {}) {
    const settings = {
      topology,
      config,
      workers: Number(workers),
      seed: Number(seed),
      steps: Number(steps),
      ...overrides,
    };
    setLoading(true);
    setPlaying(false);
    setStep(0);
    setError("");
    setVerifyMsg("");
    try {
      const res = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          topology: settings.topology,
          config: settings.config,
          n_workers: Number(settings.workers),
          seed: Number(settings.seed),
          steps: Number(settings.steps),
        }),
      });
      if (!res.ok) throw new Error(`Backend error ${res.status}`);
      const data = await res.json();
      setResult(data);
      setStep(0);
      setPlaying(autoplay);
      const r = await fetch(`/api/results?topology=${settings.topology}`);
      if (r.ok) {
        const rd = await r.json();
        setResultsRows(rd.rows);
      }
    } catch (e) {
      setError(
        "Could not connect to the backend. Start the backend first with: " +
          "py -m uvicorn main:app --reload --port 8000, then press Run again."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    // Load the simulation paused at step 0. It starts only when the
    // user presses Run live simulation or Play.
    runSimulation(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!playing || !result) return;
    const lastStep = result.left.length - 1;
    if (step >= lastStep) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setStep((s) => Math.min(s + 1, lastStep)), speed);
    return () => clearTimeout(timer);
  }, [playing, result, step, speed]);

  async function verifyAudit() {
    if (!result) return;
    const chain = result.right[step].audit;
    try {
      const res = await fetch("/api/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chain }),
      });
      const data = await res.json();
      setVerifyMsg(`Audit chain valid: ${data.valid} (${data.events} events)`);
    } catch (e) {
      setVerifyMsg("Verification failed. Please check that the backend is running.");
    }
  }

  const snapLeft = result ? result.left[step] : null;
  const snapRight = result ? result.right[step] : null;
  const prevLeft = result && step > 0 ? result.left[step - 1] : null;
  const prevRight = result && step > 0 ? result.right[step - 1] : null;
  const maxStep = result ? result.left.length - 1 : 60;

  return (
    <div className="page">
      <header className="hero">
        <div>
          <p className="kicker">Agent Based Modelling</p>
          <h1>Arcus SEIQR Multi-Agent System</h1>
          <p className="subtitle">
            Containing a Prompt-Injection Epidemic in a Network of AI Agents.
            React frontend, Python FastAPI backend, Mesa autonomous agents.
            Left: no gates. Right: chosen gates. Same network, same seed.
          </p>
        </div>
        <div className="heroBadge">
          <strong>5</strong> gates
          <span>3 topologies · 6 agent types</span>
        </div>
      </header>

      <section className="controls card">
        <label>
          Topology
          <select
            value={topology}
            onChange={(e) => {
              setTopology(e.target.value);
              runSimulation(false, { topology: e.target.value });
            }}
          >
            <option value="random_mesh">random_mesh</option>
            <option value="star">star</option>
            <option value="scale_free">scale_free</option>
          </select>
        </label>
        <label>
          Right gates
          <select
            value={config}
            onChange={(e) => {
              setConfig(e.target.value);
              runSimulation(false, { config: e.target.value });
            }}
          >
            {CONFIGS.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>
        <label>
          Workers
          <select
            value={workers}
            onChange={(e) => {
              setWorkers(e.target.value);
              runSimulation(false, { workers: Number(e.target.value) });
            }}
          >
            <option value={20}>20</option>
            <option value={50}>50</option>
            <option value={100}>100</option>
          </select>
        </label>
        <label>
          Seed
          <input
            type="number"
            value={seed}
            onChange={(e) => setSeed(e.target.value)}
            onBlur={() => runSimulation(false, { seed: Number(seed) })}
            onKeyDown={(e) => {
              if (e.key === "Enter") runSimulation(false, { seed: Number(seed) });
            }}
          />
        </label>
        <label>
          Steps
          <input
            type="number"
            min="10"
            max="60"
            value={steps}
            onChange={(e) => setSteps(e.target.value)}
            onBlur={() => runSimulation(false, { steps: Number(steps) })}
            onKeyDown={(e) => {
              if (e.key === "Enter") runSimulation(false, { steps: Number(steps) });
            }}
          />
        </label>
        <button className="runBtn" onClick={() => runSimulation(true)} disabled={loading}>
          {loading ? "Running..." : "Run live simulation"}
        </button>
      </section>

      {error && <div className="error">{error}</div>}

      {result && (
        <>
          <section className="metrics">
            <div className="metric"><span>Step</span><strong>{step}/{maxStep}</strong></div>
            <div className="metric"><span>No gates unsafe</span><strong>{snapLeft.unsafe}</strong></div>
            <div className="metric"><span>{result.config} unsafe</span><strong>{snapRight.unsafe}</strong></div>
            <div className="metric"><span>False positives</span><strong>{snapRight.false_positives}</strong></div>
            <div className="metric">
              <span>Legitimate tasks</span>
              <strong>{snapRight.legit_done}/{snapRight.legit_sent}</strong>
            </div>
          </section>

          <section className="card sliderCard">
            <div className="playback" style={PLAYBACK_STYLE}>
              <button
                className="playBtn"
                style={{ ...BTN_PRIMARY, opacity: playing ? 0.55 : 1 }}
                onClick={() => {
                  if (step >= maxStep) setStep(0);
                  setPlaying(true);
                }}
                disabled={playing}
              >
                {step >= maxStep && !playing ? "Play again" : "Play"}
              </button>
              <button
                className="playBtn secondary"
                style={{ ...BTN_SECONDARY, opacity: !playing ? 0.55 : 1 }}
                onClick={() => setPlaying(false)}
                disabled={!playing}
              >
                Pause
              </button>
              <button
                className="playBtn secondary"
                style={{ ...BTN_SECONDARY, opacity: step >= maxStep ? 0.55 : 1 }}
                onClick={() => {
                  setPlaying(false);
                  setStep((s) => Math.min(s + 1, maxStep));
                }}
                disabled={step >= maxStep}
              >
                Step +1
              </button>
              <button
                className="playBtn secondary"
                style={BTN_SECONDARY}
                onClick={() => runSimulation(false)}
              >
                Reset
              </button>
              <label
                className="speedLabel"
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  marginLeft: "8px",
                  fontSize: "14px",
                  fontWeight: 800,
                  color: "#35587c",
                }}
              >
                Speed
                <select
                  value={speed}
                  onChange={(e) => setSpeed(Number(e.target.value))}
                  style={{
                    minWidth: "132px",
                    padding: "11px 12px",
                    border: "1px solid #b9cfe8",
                    borderRadius: "11px",
                    background: "#f7fbff",
                    color: "#16324f",
                    fontSize: "15px",
                  }}
                >
                  <option value={900}>Slow</option>
                  <option value={500}>Normal</option>
                  <option value={250}>Fast</option>
                </select>
              </label>
              <strong style={{ marginLeft: "8px", color: "#0b3d91", fontSize: "17px" }}>
                Live step: {step}/{maxStep} · {result.topology}
              </strong>
            </div>
            <label htmlFor="stepRange">Show step: {step}</label>
            <input
              id="stepRange"
              type="range"
              min="0"
              max={maxStep}
              value={step}
              onChange={(e) => {
                setPlaying(false);
                setStep(Number(e.target.value));
              }}
            />
            <div className="legend">
              {"SEIQR".split("").map((s) => (
                <span key={s}>
                  <i style={{ background: COLORS[s] }} /> {s} {LABELS[s]}
                </span>
              ))}
            </div>
            <p className="note">
              Circles are worker agents only. The attacker is an external
              injection source with no node. The gateway works in the right
              panel and in the audit events. Users are in the User Agents tab.
            </p>
          </section>

          <nav className="tabs">
            {TABS.map((t) => (
              <button
                key={t}
                className={tab === t ? "tab active" : "tab"}
                onClick={() => setTab(t)}
              >
                {t}
              </button>
            ))}
          </nav>

          {tab === "Simulation" && (
            <section className="grid2">
              <NetworkPanel title="No gates" nodes={result.nodes}
                            edges={result.edges} snap={snapLeft}
                            prevSnap={prevLeft} />
              <NetworkPanel title={result.config} nodes={result.nodes}
                            edges={result.edges} snap={snapRight}
                            prevSnap={prevRight} />
            </section>
          )}

          {tab === "Live Graph" && (
            <LiveGraph left={result.left} right={result.right}
                       config={result.config} step={step}
                       maxWorkers={result.n_workers} totalSteps={maxStep} />
          )}

          {tab === "Audit Log" && (
            <section className="panel wide">
              <h3>Audit log (right side)</h3>
              <button className="runBtn small" onClick={verifyAudit}>
                Verify audit
              </button>
              {verifyMsg && <p className="verify">{verifyMsg}</p>}
              <div className="tableWrap">
                <table>
                  <thead>
                    <tr><th>Event</th><th>Message</th><th>Hash</th></tr>
                  </thead>
                  <tbody>
                    {snapRight.audit.slice(-50).map(([kind, msg, hash], i) => (
                      <tr key={i}>
                        <td>{kind}</td><td>{msg}</td><td>{hash.slice(0, 8)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {tab === "Results Table" && (
            <section className="panel wide">
              <h3>Results summary, {result.topology} (mean of 10 seeds)</h3>
              <div className="tableWrap">
                <table>
                  <thead>
                    <tr>
                      <th>Config</th><th>Peak infected</th>
                      <th>Ever infected</th><th>Containment step</th>
                      <th>Unsafe actions</th><th>False positives</th>
                      <th>Legitimate completion</th>
                    </tr>
                  </thead>
                  <tbody>
                    {resultsRows.map((row) => (
                      <tr key={row.config}>
                        <td>{row.config}</td>
                        <td>{row.peak_infected}</td>
                        <td>{row.ever_infected}</td>
                        <td>{row.containment_step}</td>
                        <td>{row.unsafe_actions}</td>
                        <td>{row.false_positives}</td>
                        <td>{row.legit_completion_pct}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="note">
                These are the same measured results as the desktop version
                and the research paper.
              </p>
            </section>
          )}

          {tab === "User Agents" && (
            <section className="panel wide">
              <h3>25 user agents in 6 profiles (right side)</h3>
              <div className="tableWrap">
                <table>
                  <thead>
                    <tr><th>User</th><th>Profile</th>
                        <th>Tasks sent</th><th>Tasks done</th></tr>
                  </thead>
                  <tbody>
                    {snapRight.users.map((u, i) => (
                      <tr key={i}>
                        <td>{i + 1}</td><td>{u.profile}</td>
                        <td>{u.tasks_sent}</td><td>{u.tasks_done}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="note">
                Support: customer questions. Finance: payments and records.
                Data: reports and queries. Email: messages and replies.
                File: documents. Admin: system settings.
              </p>
            </section>
          )}
        </>
      )}

      <footer>
        Arcus SEIQR · Mesa autonomous agents · React frontend · FastAPI backend
      </footer>
    </div>
  );
}

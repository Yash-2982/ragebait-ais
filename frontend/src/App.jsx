import React, { useMemo, useState } from "react";
import "./styles.css";
import Controls from "./components/Controls.jsx";
import Arena from "./components/Arena.jsx";
import { createDebate, runDebate } from "./api.js";

export default function App() {
  const [config, setConfig] = useState({
    topic: "Should companies adopt a 4-day workweek?",
    rounds: 3,
    heat_level: 3,
    style: "sports-caster",
    time_limit_chars: 800,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const canStart = useMemo(() => config.topic?.trim().length >= 3, [config.topic]);

  async function onStart() {
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const created = await createDebate(config);
      const ran = await runDebate(created.debate_id);
      setResult(ran);
    } catch (e) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand__logo">⚡</span>
          <div className="brand__text">
            <div className="brand__title">Ragebait AIs</div>
            <div className="brand__subtitle">
              Multi-Agent Debate Arena • Pro vs Con • Judge AI
            </div>
          </div>
        </div>

        <div className="topbar__hint">
          <span className="chip">Ideas, not people</span>
          <span className="chip chip--soft">Safe heat</span>
          <span className="chip chip--soft">Strict judge JSON</span>
        </div>
      </header>

      <main className="grid">
        <section className="panel panel--left">
          <Controls
            config={config}
            setConfig={setConfig}
            onStart={onStart}
            disabled={!canStart || loading}
            loading={loading}
          />
          {error ? <div className="errorbox">{error}</div> : null}
          {result?.status === "REFUSED" ? (
            <div className="refusebox">
              <div className="refusebox__title">Topic refused</div>
              <div className="refusebox__body">{result.refusal_reason}</div>
            </div>
          ) : null}
        </section>

        <section className="panel panel--arena">
          <Arena result={result} />
        </section>
      </main>

      <footer className="footer">
        <span>Ragebait AIs • Local dev backend:8000 • frontend:5173</span>
      </footer>
    </div>
  );
}
import React, { useEffect, useMemo, useRef, useState } from "react";
import Scoreboard from "./Scoreboard.jsx";
import JudgeVerdict from "./JudgeVerdict.jsx";

function safeJsonParse(s) {
  try {
    return JSON.parse(s);
  } catch {
    return null;
  }
}

function typewriterFrames(text, step = 2) {
  const frames = [];
  for (let i = 0; i <= text.length; i += step) {
    frames.push(text.slice(0, i));
  }
  if (frames[frames.length - 1] !== text) frames.push(text);
  return frames;
}

export default function Arena({ result }) {
  const transcript = result?.transcript || [];
  const isReady = !!result && result.status === "COMPLETED";

  const [playIdx, setPlayIdx] = useState(-1);
  const [display, setDisplay] = useState([]);
  const [lastVerdict, setLastVerdict] = useState(null);
  const [hype, setHype] = useState(0);
  const timers = useRef([]);

  const winner = result?.winner || null;
  const rounds = result?.rounds || [];
  const finalBest = result?.best_line;

  function clearTimers() {
    timers.current.forEach((t) => clearTimeout(t));
    timers.current = [];
  }

  useEffect(() => {
    clearTimers();
    setPlayIdx(-1);
    setDisplay([]);
    setLastVerdict(null);
    setHype(0);

    if (!isReady) return;

    const t0 = setTimeout(() => setPlayIdx(0), 400);
    timers.current.push(t0);

    return () => clearTimers();
  }, [isReady, result?.debate_id]);

  useEffect(() => {
    if (!isReady) return;
    if (playIdx < 0 || playIdx >= transcript.length) return;

    const msg = transcript[playIdx];
    const isJudge = msg.speaker === "judge";
    const fullText = msg.text;
    const frames = typewriterFrames(fullText, isJudge ? 6 : 3);

    const entry = {
      id: msg.id,
      speaker: msg.speaker,
      round: msg.round,
      isJudge,
      fullText,
      textShown: "",
    };

    setDisplay((d) => [...d, entry]);

    frames.forEach((frame, i) => {
      const ti = setTimeout(() => {
        setDisplay((d) => {
          const copy = [...d];
          const idx = copy.findIndex((x) => x.id === msg.id);
          if (idx >= 0) copy[idx] = { ...copy[idx], textShown: frame };
          return copy;
        });

        if (i === frames.length - 1 && isJudge) {
          const obj = safeJsonParse(fullText);
          if (obj) {
            setLastVerdict(obj);
            const pa = obj?.scores?.debater_a?.persuasion ?? 0;
            const pb = obj?.scores?.debater_b?.persuasion ?? 0;
            const hypeVal = Math.max(0, Math.min(100, ((pa + pb) / 20) * 100));
            setHype(hypeVal);
          }
        }
      }, i * (isJudge ? 18 : 22));
      timers.current.push(ti);
    });

    const duration = frames.length * (isJudge ? 18 : 22);
    const gap = isJudge ? 520 : 360;

    const tNext = setTimeout(() => {
      setPlayIdx((x) => x + 1);
    }, duration + gap);

    timers.current.push(tNext);
  }, [playIdx, isReady, transcript]);

  const currentRoundName = useMemo(() => {
    if (display.length === 0) return null;
    return display[display.length - 1]?.round || null;
  }, [display]);

  const aMessages = display.filter((m) => m.speaker === "debater_a").slice(-3);
  const bMessages = display.filter((m) => m.speaker === "debater_b").slice(-3);

  return (
    <div className="arena">
      <Scoreboard lastVerdict={lastVerdict} winner={winner} roundName={currentRoundName} />

      <div className="arena__stage">
        <div className="arena__gridfx" />

        {!result ? (
          <div className="arena__idle">
            <div className="idlecard">
              <div className="idlecard__title">Welcome to Ragebait AIs</div>
              <div className="idlecard__text">
                Pick a topic, press <b>START FIGHT</b>, and watch both sides battle it out.
              </div>
            </div>
          </div>
        ) : (
          <div className="arena__columns">
            <div className="debater-panel">
              <div className="debater__title">PRO • Debater A</div>
              <div className="debater__feed">
                {aMessages.map((m) => (
                  <div className="bubble bubble--a" key={m.id}>
                    <div className="bubble__meta">
                      {m.id} • {m.round}
                    </div>
                    <div className="bubble__text">{m.textShown}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="judge-panel">
              <JudgeVerdict verdict={lastVerdict} />
            </div>

            <div className="debater-panel">
              <div className="debater__title">CON • Debater B</div>
              <div className="debater__feed">
                {bMessages.map((m) => (
                  <div className="bubble bubble--b" key={m.id}>
                    <div className="bubble__meta">
                      {m.id} • {m.round}
                    </div>
                    <div className="bubble__text">{m.textShown}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="hype">
        <div className="hype__label">HYPE BAR</div>
        <div className="hype__track">
          <div className="hype__fill" style={{ width: `${hype}%` }} />
          <div className="hype__shine" />
        </div>
        <div className="hype__val">{Math.round(hype)}%</div>
      </div>

      {isReady && playIdx >= transcript.length ? (
        <div className="results">
          <div className="results__banner">
            <span className="results__tag">WINNER</span>
            <span className="results__winner">{winner || "tie"}</span>
          </div>

          <div className="results__grid">
            <div className="results__card">
              <div className="results__cardTitle">Best line of the match</div>
              <div className="results__cardBody">
                <span className="chip">{finalBest?.speaker}</span>{" "}
                <span className="quote">“{finalBest?.text}”</span>
              </div>
            </div>

            <div className="results__card">
              <div className="results__cardTitle">Round breakdown</div>
              <div className="results__cardBody">
                {rounds.map((r, idx) => (
                  <div className="roundrow" key={idx}>
                    <span className="chip chip--soft">{r.round_name}</span>
                    <span className="roundrow__mini">judge stored ✓</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
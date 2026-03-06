import React, { useMemo } from "react";

function avgScore(scores) {
  const keys = ["logic", "evidence", "persuasion", "clarity", "tone_control"];
  const sum = keys.reduce((acc, k) => acc + (Number(scores?.[k] ?? 0)), 0);
  return sum / keys.length;
}

export default function Scoreboard({ lastVerdict, winner, roundName }) {
  const a = lastVerdict?.scores?.debater_a;
  const b = lastVerdict?.scores?.debater_b;

  const aAvg = useMemo(() => (a ? avgScore(a) : null), [a]);
  const bAvg = useMemo(() => (b ? avgScore(b) : null), [b]);

  return (
    <div className="scoreboard">
      <div className="scoreboard__left">
        <div className="scorecard scorecard--a">
          <div className="scorecard__title">DEBATER A • PRO</div>
          <div className="scorecard__big">{aAvg == null ? "—" : aAvg.toFixed(1)}</div>
          <div className="scorecard__meta">logic • evidence • persuasion • clarity • tone</div>
        </div>
      </div>

      <div className="scoreboard__center">
        <div className="roundpill">
          <span className="roundpill__label">ROUND</span>
          <span className="roundpill__value">{roundName || "—"}</span>
        </div>
        <div className="winnerpill">
          <span className="winnerpill__label">MATCH</span>
          <span className="winnerpill__value">{winner || "—"}</span>
        </div>
      </div>

      <div className="scoreboard__right">
        <div className="scorecard scorecard--b">
          <div className="scorecard__title">DEBATER B • CON</div>
          <div className="scorecard__big">{bAvg == null ? "—" : bAvg.toFixed(1)}</div>
          <div className="scorecard__meta">logic • evidence • persuasion • clarity • tone</div>
        </div>
      </div>
    </div>
  );
}
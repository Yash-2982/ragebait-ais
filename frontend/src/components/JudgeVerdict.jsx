import React from "react";

export default function JudgeVerdict({ verdict }) {
  if (!verdict) {
    return (
      <div className="judgebot">
        <div className="judgebot__head">⚖️</div>
        <div className="judgebot__body">
          <div className="judgebot__title">Judge AI</div>
          <div className="judgebot__text">Waiting for the next round to score.</div>
        </div>
      </div>
    );
  }

  const reasons = verdict.key_reasons || [];
  const fa = verdict.fallacies_detected?.debater_a || [];
  const fb = verdict.fallacies_detected?.debater_b || [];
  const best = verdict.best_line;

  return (
    <div className="judgebot judgebot--drop">
      <div className="judgebot__head">⚖️</div>
      <div className="judgebot__body">
        <div className="judgebot__title">Judge AI Verdict</div>
        <div className="judgebot__winner">
          Winner: <span className="judgebot__winnerVal">{verdict.winner}</span>
        </div>

        <div className="judgebot__section">
          <div className="judgebot__sectionTitle">Key Reasons</div>
          <ul className="judgebot__list">
            {reasons.length ? reasons.map((r, idx) => <li key={idx}>{r}</li>) : <li>—</li>}
          </ul>
        </div>

        <div className="judgebot__section">
          <div className="judgebot__sectionTitle">Best Line</div>
          <div className="bestline">
            <span className="bestline__speaker">{best?.speaker}</span>
            <span className="bestline__text">“{best?.text}”</span>
          </div>
        </div>

        <div className="judgebot__section">
          <div className="judgebot__sectionTitle">Fallacies Detected</div>
          <div className="chips">
            {(fa.length ? fa : ["none (A)"]).map((x, i) => (
              <span className="chip chip--warn" key={"a" + i}>{x}</span>
            ))}
            {(fb.length ? fb : ["none (B)"]).map((x, i) => (
              <span className="chip chip--warn" key={"b" + i}>{x}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
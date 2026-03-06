import React from "react";

export default function Controls({ config, setConfig, onStart, disabled, loading }) {
  function upd(key, val) {
    setConfig((c) => ({ ...c, [key]: val }));
  }

  return (
    <div className="controls">
      <div className="controls__title">Arena Controls</div>

      <label className="field">
        <div className="field__label">Topic</div>
        <input
          className="input neon"
          value={config.topic}
          onChange={(e) => upd("topic", e.target.value)}
          placeholder="RageBait em.."
        />
      </label>

      <div className="row">
        <label className="field">
          <div className="field__label">Rounds</div>
          <input
            className="input neon"
            type="number"
            min="1"
            max="5"
            value={config.rounds}
            onChange={(e) => upd("rounds", Number(e.target.value))}
          />
        </label>

        <label className="field">
          <div className="field__label">Heat (1–5)</div>
          <input
            className="input neon"
            type="number"
            min="1"
            max="5"
            value={config.heat_level}
            onChange={(e) => upd("heat_level", Number(e.target.value))}
          />
        </label>
      </div>

      <div className="row">
        <label className="field">
          <div className="field__label">Style</div>
          <select
            className="input neon"
            value={config.style}
            onChange={(e) => upd("style", e.target.value)}
          >
            <option value="meme">meme</option>
            <option value="formal">formal</option>
            <option value="sports-caster">sports-caster</option>
            <option value="anime-narrator">anime-narrator</option>
          </select>
        </label>

        <label className="field">
          <div className="field__label">Char Limit</div>
          <input
            className="input neon"
            type="number"
            min="200"
            max="1600"
            value={config.time_limit_chars}
            onChange={(e) => upd("time_limit_chars", Number(e.target.value))}
          />
        </label>
      </div>

      <button className="btn start" onClick={onStart} disabled={disabled}>
        {loading ? (
          <>
            <span className="spinner" /> Summoning the arena…
          </>
        ) : (
          <>START FIGHT</>
        )}
      </button>

      <div className="controls__note">
        Heat 4–5 = punchy roasts of <b>ideas</b> only. Judge penalizes bad tone.
      </div>
    </div>
  );
}
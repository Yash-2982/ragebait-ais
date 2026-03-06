const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function createDebate(config) {
  const res = await fetch(`${API_BASE}/api/debates`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(config),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function runDebate(debateId) {
  const res = await fetch(`${API_BASE}/api/debates/${debateId}/run`, {
    method: "POST",
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getDebate(debateId) {
  const res = await fetch(`${API_BASE}/api/debates/${debateId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
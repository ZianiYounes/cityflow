const AUTH = "/api/auth";
const TRIPS = "/api/trips";
const AI = "/api/ai";
const FLEET = "/api/fleet";
const STATIONS = "/api/stations";

function authHeader() {
  try {
    const t = localStorage.getItem("cf_token");
    return t ? { Authorization: `Bearer ${t}` } : {};
  } catch {
    return {};
  }
}

export async function login(email, password) {
  const r = await fetch(`${AUTH}/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!r.ok) throw new Error("invalid_credentials");
  return r.json();
}

export async function me(token) {
  const r = await fetch(`${AUTH}/v1/auth/me`, { headers: { Authorization: `Bearer ${token}` } });
  if (!r.ok) throw new Error("unauthorized");
  return r.json();
}

export async function listUsers() {
  const r = await fetch(`${AUTH}/v1/auth/users`, { headers: authHeader() });
  if (!r.ok) throw new Error("forbidden");
  return r.json();
}

export async function assignRole(userId, role) {
  const r = await fetch(`${AUTH}/v1/auth/users/${userId}/roles`, {
    method: "POST",
    headers: { ...authHeader(), "Content-Type": "application/json" },
    body: JSON.stringify({ role }),
  });
  if (!r.ok) throw new Error("forbidden");
  return r.json();
}

export async function listTrips() {
  const r = await fetch(`${TRIPS}/v1/trips`, { headers: authHeader() });
  if (!r.ok) throw new Error("trips_error");
  return r.json();
}

export async function tripStats() {
  const r = await fetch(`${TRIPS}/v1/trips/stats`, { headers: authHeader() });
  if (!r.ok) throw new Error("stats_error");
  return r.json();
}

export async function createTrip(payload) {
  const r = await fetch(`${TRIPS}/v1/trips`, {
    method: "POST",
    headers: { ...authHeader(), "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, data };
}

export async function listFleet({ limit = 60, skip = 0, status } = {}) {
  const qs = new URLSearchParams({ limit, skip });
  if (status) qs.set("status", status);
  const r = await fetch(`${FLEET}/v1/fleet?${qs}`, { headers: authHeader() });
  if (!r.ok) throw new Error("fleet_error");
  return r.json(); // { total, items }
}

export async function repairVehicle(id) {
  const r = await fetch(`${FLEET}/v1/fleet/${id}/repair`, { method: "POST", headers: authHeader() });
  if (!r.ok) throw new Error("repair_error");
  return r.json();
}

export async function listStations() {
  const r = await fetch(`${STATIONS}/v1/stations`, { headers: authHeader() });
  if (!r.ok) throw new Error("stations_error");
  return r.json();
}

export async function aiChat(message) {
  const r = await fetch(`${AI}/v1/ai/chat`, {
    method: "POST",
    headers: { ...authHeader(), "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!r.ok) throw new Error("ai_error");
  return r.json();
}

export async function pingService(svc) {
  const r = await fetch(`/api/${svc}/health`);
  if (!r.ok) throw new Error("down");
  return r.json();
}



export async function loadTest(n = 500) {
  const r = await fetch(`${TRIPS}/v1/trips/loadtest`, {
    method: "POST",
    headers: { ...authHeader(), "Content-Type": "application/json" },
    body: JSON.stringify({ n }),
  });
  if (!r.ok) throw new Error("loadtest_error");
  return r.json();
}

// ---- BONUS : RAG (reponse + passages sources) ----
export async function aiRag(message) {
  const r = await fetch(`${AI}/v1/ai/rag`, {
    method: "POST",
    headers: { ...authHeader(), "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  if (!r.ok) throw new Error("rag_error");
  return r.json(); // { reply, sources: [...] }
}

// ---- BONUS : snapshot flotte (pour le fil d'alertes temps reel) ----
export async function fleetSnapshot(limit = 1000) {
  const r = await fetch(`${FLEET}/v1/fleet?limit=${limit}`, { headers: authHeader() });
  if (!r.ok) throw new Error("fleet_error");
  return r.json(); // { total, items }
}

// ---- BONUS : metriques Prometheus brutes d'un service ----
export async function serviceMetrics(svc) {
  const r = await fetch(`/api/${svc}/metrics`);
  if (!r.ok) throw new Error("metrics_error");
  return r.text(); // format texte Prometheus
}

import { useEffect, useState } from "react";
import { serviceMetrics, pingService } from "../lib/api.js";

// BONUS observabilite : lit l'endpoint /metrics (Prometheus) de chaque service et
// affiche requetes, erreurs (4xx/5xx) et latence moyenne. Les compteurs
// cityflow_http_* sont exposes par l'instrumentation des services (observability.py).
const SERVICES = [
  { key: "auth", label: "Auth", port: 8000 },
  { key: "trips", label: "Trips", port: 8002 },
  { key: "payments", label: "Payments", port: 8003 },
  { key: "stations", label: "Stations", port: 8004 },
  { key: "fleet", label: "Fleet", port: 8005 },
  { key: "ai", label: "AI", port: 8006 },
  { key: "storage", label: "Storage", port: 8007 },
];

function parseMetrics(text) {
  let total = 0, errors = 0, latSum = 0, latCount = 0;
  for (const line of text.split("\n")) {
    if (!line || line.startsWith("#")) continue;
    const val = parseFloat(line.slice(line.lastIndexOf(" ") + 1));
    if (Number.isNaN(val)) continue;
    if (line.startsWith("cityflow_http_requests_total")) {
      total += val;
      const m = line.match(/status="(\d)/);
      if (m && (m[1] === "4" || m[1] === "5")) errors += val;
    } else if (line.startsWith("cityflow_http_request_seconds_sum")) {
      latSum += val;
    } else if (line.startsWith("cityflow_http_request_seconds_count")) {
      latCount += val;
    }
  }
  return { total, errors, avgMs: latCount ? (latSum / latCount) * 1000 : null };
}

export default function Observabilite() {
  const [data, setData] = useState({});

  useEffect(() => {
    let stop = false;
    async function tick() {
      for (const s of SERVICES) {
        let up = false;
        try { await pingService(s.key); up = true; } catch { up = false; }
        let m = null;
        if (up) { try { m = parseMetrics(await serviceMetrics(s.key)); } catch { m = null; } }
        if (!stop) setData((d) => ({ ...d, [s.key]: { up, m } }));
      }
    }
    tick();
    const t = setInterval(tick, 5000);
    return () => { stop = true; clearInterval(t); };
  }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Observabilite</h1>
          <p>Metriques Prometheus (/metrics) par service : requetes, erreurs, latence. Rafraichi toutes les 5 s.</p>
        </div>
        <span className="live"><i className="live__dot" />live</span>
      </div>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(220px,1fr))", gap: 14 }}>
        {SERVICES.map((s) => {
          const d = data[s.key] || {};
          const m = d.m;
          const errRate = m && m.total ? (100 * m.errors / m.total) : 0;
          return (
            <div key={s.key} style={{ background: "#fff", borderRadius: 14, padding: 16, boxShadow: "0 1px 3px rgba(20,19,38,.06)" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 10 }}>
                <span style={{ width: 9, height: 9, borderRadius: "50%", background: d.up ? "#2ecc71" : "#e5484d" }} />
                <strong>{s.label}</strong>
                <span style={{ marginLeft: "auto", fontSize: 12, color: "#9a97aa" }}>:{s.port}</span>
              </div>
              {!d.up ? (
                <div style={{ color: "#e5484d", fontSize: 13 }}>Injoignable</div>
              ) : !m || m.total === 0 ? (
                <div style={{ color: "#9a97aa", fontSize: 12.5 }}>En attente de trafic (ou service non instrumente).</div>
              ) : (
                <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <Row label="Requetes" value={Math.round(m.total)} />
                  <Row label="Erreurs" value={`${Math.round(m.errors)} (${errRate.toFixed(1)}%)`} warn={errRate > 0} />
                  <Row label="Latence moy." value={m.avgMs != null ? `${m.avgMs.toFixed(1)} ms` : "—"} />
                </div>
              )}
            </div>
          );
        })}
      </section>
    </>
  );
}

function Row({ label, value, warn }) {
  return (
    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13.5 }}>
      <span style={{ color: "#6b6880" }}>{label}</span>
      <span style={{ fontWeight: 700, color: warn ? "#e5484d" : "#151321" }}>{value}</span>
    </div>
  );
}

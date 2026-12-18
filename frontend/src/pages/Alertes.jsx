import { useEffect, useState, useRef } from "react";
import { fleetSnapshot } from "../lib/api.js";

// BONUS temps reel : fil d'alertes vivant. On interroge l'etat de la flotte et on
// genere les memes alertes que le pipeline Kafka -> Spark (batterie faible, hors
// zone, en panne). En production, ce flux est alimente par le consumer Spark ;
// ici on le derive de l'etat courant pour une demo autonome.
const PARIS = { latMin: 48.80, latMax: 48.91, lngMin: 2.25, lngMax: 2.42 };

function buildAlerts(items) {
  const out = [];
  for (const v of items) {
    const id = v.vehicle_id;
    if (v.battery_pct != null && v.battery_pct < 15)
      out.push({ key: `bat-${id}`, level: "warn", type: "Batterie faible", vehicle: id, detail: `${v.battery_pct}% de batterie` });
    if (["maintenance", "broken", "panne", "hs", "out_of_service"].includes((v.status || "").toLowerCase()))
      out.push({ key: `pan-${id}`, level: "crit", type: "Vehicule en panne", vehicle: id, detail: `statut ${v.status}` });
    if (v.lat != null && v.lng != null &&
        (v.lat < PARIS.latMin || v.lat > PARIS.latMax || v.lng < PARIS.lngMin || v.lng > PARIS.lngMax))
      out.push({ key: `zone-${id}`, level: "warn", type: "Hors zone", vehicle: id, detail: "vehicule sorti de la zone Paris" });
  }
  return out;
}

export default function Alertes() {
  const [alerts, setAlerts] = useState([]);
  const [count, setCount] = useState(0);
  const idxRef = useRef(0);

  useEffect(() => {
    let stop = false;
    async function tick() {
      try {
        const snap = await fleetSnapshot(1000);
        if (stop) return;
        const current = buildAlerts(snap.items || []);
        setCount(current.length);
        // flux vivant : a chaque scan on fait remonter un lot d'alertes courantes, horodatees
        if (current.length) {
          const now = new Date().toLocaleTimeString("fr-FR");
          const start = idxRef.current % current.length;
          const n = Math.min(6, current.length);
          const batch = [];
          for (let k = 0; k < n; k++) {
            const a = current[(start + k) % current.length];
            batch.push({ ...a, key: `${a.key}-${Date.now()}-${k}`, at: now });
          }
          idxRef.current = (start + n) % current.length;
          setAlerts((prev) => [...batch, ...prev].slice(0, 60));
        }
      } catch { /* service injoignable : on reessaie au prochain tick */ }
    }
    tick();
    const t = setInterval(tick, 4000);
    return () => { stop = true; clearInterval(t); };
  }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Alertes temps reel</h1>
          <p>Flux type Kafka / Spark : batterie faible, hors zone, pannes. Rafraichi toutes les 4 s.</p>
        </div>
        <span className="live"><i className="live__dot" />{count} actives</span>
      </div>

      {alerts.length === 0 ? (
        <section className="panel"><div className="empty">Aucune alerte pour le moment. Lance le simulateur ou attends le prochain scan.</div></section>
      ) : (
        <section style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {alerts.map((a, i) => (
            <div key={a.key + i} style={{
              display: "flex", alignItems: "center", gap: 12, padding: "12px 14px",
              borderRadius: 12, background: "#fff", borderLeft: `4px solid ${a.level === "crit" ? "#e5484d" : "#f5a623"}`,
              boxShadow: "0 1px 3px rgba(20,19,38,.06)",
            }}>
              <span style={{ fontSize: 18 }}>{a.level === "crit" ? "🔴" : "🟠"}</span>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 700 }}>{a.type} — vehicule #{a.vehicle}</div>
                <div style={{ fontSize: 13, color: "#6b6880" }}>{a.detail}</div>
              </div>
              <span style={{ fontSize: 12.5, color: "#9a97aa" }}>{a.at}</span>
            </div>
          ))}
        </section>
      )}
    </>
  );
}

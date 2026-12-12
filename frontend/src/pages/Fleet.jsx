import { useEffect, useState, useCallback } from "react";
import { listFleet, repairVehicle } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { can } from "../lib/roles.js";

const STATUS = {
  available: "Disponible", in_use: "En course", maintenance: "Maintenance",
  low_battery: "Batterie faible", fault: "En panne",
};
const FILTERS = [
  { v: "", label: "Tous" },
  { v: "available", label: "Disponibles" },
  { v: "in_use", label: "En course" },
  { v: "low_battery", label: "Batterie faible" },
  { v: "fault", label: "En panne" },
];
const PREFIX = { bike: "BK", scooter: "SC", car: "CR" };
const vid = (v) => `${PREFIX[v.type] || "VH"}-${String(v.vehicle_id).padStart(4, "0")}`;
const batteryColor = (p) => (p < 20 ? "var(--danger)" : p < 55 ? "var(--warn)" : "var(--eco)");

const Icon = ({ type }) => {
  if (type === "car") {
    return (
      <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        <path d="M3 13l2-5a2 2 0 0 1 1.9-1.3h10.2A2 2 0 0 1 19 8l2 5" />
        <path d="M3 13h18v4a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H6v1a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z" />
      </svg>
    );
  }
  if (type === "scooter") {
    return (
      <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="6" cy="18" r="2.5" /><circle cx="18" cy="18" r="2.5" />
        <path d="M8.5 18h7l2-11h2" /><path d="M15.5 7 6 18" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="5.5" cy="17.5" r="3.2" /><circle cx="18.5" cy="17.5" r="3.2" />
      <path d="M5.5 17.5 10 8h4.5l2 4" /><path d="M10 8l4 9.5" />
    </svg>
  );
};

export default function Fleet() {
  const { user } = useAuth();
  const roles = user?.roles || [];
  const [data, setData] = useState({ total: 0, items: [] });
  const [status, setStatus] = useState("");
  const [state, setState] = useState("loading");

  const load = useCallback(() => {
    setState("loading");
    listFleet({ limit: 60, status })
      .then((d) => { setData(d); setState("ok"); })
      .catch(() => setState("error"));
  }, [status]);

  useEffect(() => { load(); }, [load]);

  const repair = async (id) => {
    try { await repairVehicle(id); load(); } catch {}
  };

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Flotte</h1>
          <p>
            {state === "ok"
              ? `${data.total.toLocaleString("fr-FR")} vehicules au total, ${data.items.length} affiches.`
              : "Etat des vehicules, batterie et position."}
          </p>
        </div>
        <select className="search" value={status} onChange={(e) => setStatus(e.target.value)}>
          {FILTERS.map((f) => <option key={f.v} value={f.v}>{f.label}</option>)}
        </select>
      </div>

      {state === "error" && <div className="empty">Service fleet injoignable. Lance le service (port 8005).</div>}
      {state === "loading" && <div className="empty">Chargement...</div>}

      {state === "ok" && (
        <section className="fleet-grid">
          {data.items.map((v) => (
            <div className="vcard" key={v.vehicle_id}>
              <div className="vcard__top">
                <span className="vcard__icon"><Icon type={v.type} /></span>
                <span className={"chip chip--" + v.status}>{STATUS[v.status] || v.status}</span>
              </div>
              <div className="vcard__id">{vid(v)}</div>
              <div className="vcard__station">Station {v.current_station_id ?? "-"}</div>
              <div className="battery">
                <div className="battery__bar">
                  <div className="battery__fill" style={{ width: (v.battery_pct || 0) + "%", background: batteryColor(v.battery_pct || 0) }} />
                </div>
                <div className="battery__txt"><span>Batterie</span><span>{v.battery_pct ?? 0} %</span></div>
              </div>
              {(v.status === "fault" || v.status === "low_battery") && can(roles, "vehicle.repair") && (
                <button className="vcard__btn" onClick={() => repair(v.vehicle_id)}>Marquer repare</button>
              )}
            </div>
          ))}
        </section>
      )}
    </>
  );
}

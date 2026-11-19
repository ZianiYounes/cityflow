import { useEffect, useState, useCallback } from "react";
import { listUsers, assignRole, tripStats, loadTest } from "../lib/api.js";
import "./Admin.css";

const ROLES = ["admin", "fleet_manager", "analyst", "ops", "service_account"];
const eur = (c) => (c / 100).toLocaleString("fr-FR", { style: "currency", currency: "EUR" });
const num = (n) => (n ?? 0).toLocaleString("fr-FR");

export default function Admin() {
  const [users, setUsers] = useState([]);
  const [state, setState] = useState("loading");
  const [busy, setBusy] = useState(null);
  const [stats, setStats] = useState(null);
  const [bf, setBf] = useState(null); // { running } | { created, ms }

  const load = useCallback(() => {
    setState("loading");
    listUsers()
      .then((d) => { setUsers(d); setState("ok"); })
      .catch(() => setState("error"));
    tripStats().then(setStats).catch(() => setStats(null));
  }, []);

  useEffect(() => { load(); }, [load]);

  const addRole = async (userId, role) => {
    if (!role) return;
    setBusy(userId);
    try { await assignRole(userId, role); await load(); } catch {} finally { setBusy(null); }
  };

  const blackFriday = async () => {
    setBf({ running: true });
    try {
      const r = await loadTest(500);
      setBf(r);
      load(); // rafraichit KPIs + logs
    } catch {
      setBf({ error: true });
    }
  };

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Administration</h1>
          <p>Supervision de la plateforme, logs et gestion des roles.</p>
        </div>
        <button className="btn" onClick={blackFriday} disabled={bf?.running}>
          {bf?.running ? "Generation..." : "⚡ Simuler Black Friday (+500)"}
        </button>
      </div>

      {bf && !bf.running && (
        <div className={"bf-banner" + (bf.error ? " bf-banner--err" : "")}>
          {bf.error
            ? "Erreur : service trips injoignable ou droits insuffisants."
            : `Pic absorbe : ${bf.created} trajets crees en ${bf.ms} ms. La plateforme tient la charge.`}
        </div>
      )}

      {/* KPIs plateforme */}
      <section className="kpis">
        <div className="kpi">
          <div className="kpi__label">Trajets</div>
          <div className="kpi__value">{stats ? num(stats.total_trips) : "..."}</div>
          <div className="kpi__hint">total enregistres</div>
        </div>
        <div className="kpi">
          <div className="kpi__label">Chiffre d'affaires</div>
          <div className="kpi__value">{stats ? eur(stats.revenue_cents) : "..."}</div>
          <div className="kpi__hint">hors trajets annules</div>
        </div>
        <div className="kpi">
          <div className="kpi__label">Utilisateurs</div>
          <div className="kpi__value">{num(users.length)}</div>
          <div className="kpi__hint">comptes actifs</div>
        </div>
        <div className="kpi">
          <div className="kpi__label">Trajets annules</div>
          <div className="kpi__value">{stats ? num(stats.by_status?.cancelled) : "..."}</div>
          <div className="kpi__hint">Saga compensee</div>
        </div>
      </section>

      {/* Logs : achats par semaine (bonus prof) */}
      <section className="panel">
        <div className="panel__head">
          <h2>Logs : achats par semaine</h2>
          <span className="muted">12 dernieres semaines</span>
        </div>
        {!stats && <div className="empty">Service trips injoignable, ou tu n'es pas admin/analyste.</div>}
        {stats && (
          <div className="table-wrap">
            <table className="table">
              <thead><tr><th>Semaine</th><th>Trajets</th><th>Achats (CA)</th></tr></thead>
              <tbody>
                {stats.by_week.map((w) => (
                  <tr key={w.semaine}>
                    <td className="mono">{w.semaine}</td>
                    <td>{num(w.trajets)}</td>
                    <td>{eur(w.revenue_cents)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Gestion des utilisateurs et des roles */}
      <section className="panel">
        <div className="panel__head"><h2>Utilisateurs et roles</h2></div>
        {state === "error" && <div className="empty">Service auth injoignable, ou tu n'es pas admin.</div>}
        {state === "ok" && (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr><th>#</th><th>Email</th><th>Roles</th><th>Attribuer</th></tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="mono">{u.id}</td>
                    <td>{u.email}</td>
                    <td>
                      <div className="rolechips">
                        {u.roles.length ? u.roles.map((r) => <span key={r} className="chip chip--in_use">{r}</span>) : <span className="muted">aucun</span>}
                      </div>
                    </td>
                    <td>
                      <select className="search" disabled={busy === u.id} defaultValue="" onChange={(e) => { addRole(u.id, e.target.value); e.target.value = ""; }}>
                        <option value="" disabled>Ajouter un role...</option>
                        {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}

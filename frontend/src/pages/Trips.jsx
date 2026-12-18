import { useEffect, useState, useCallback } from "react";
import { listTrips } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";
import { can } from "../lib/roles.js";
import PaymentModal from "../components/PaymentModal.jsx";

const STATUS = { ongoing: "En cours", finished: "Termine", reserved: "Reserve", cancelled: "Annule" };

export default function Trips() {
  const { user } = useAuth();
  const roles = user?.roles || [];
  const [trips, setTrips] = useState([]);
  const [state, setState] = useState("loading"); // loading | ok | error
  const [pay, setPay] = useState(false);

  const load = useCallback((silent) => {
    if (!silent) setState("loading");
    listTrips()
      .then((data) => { setTrips(data); setState("ok"); })
      .catch(() => setState("error"));
  }, []);

  // Chargement initial + rafraichissement auto toutes les 3s (sans clignotement).
  useEffect(() => {
    load();
    const id = setInterval(() => load(true), 3000);
    return () => clearInterval(id);
  }, [load]);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Trajets</h1>
          <p>Historique et trajets en cours (donnees reelles du service trips).</p>
        </div>
        {can(roles, "trip.create") && (
          <button className="btn" onClick={() => setPay(true)}>Nouveau trajet</button>
        )}
      </div>

      <section className="panel">
        <div className="panel__head">
          <h2>{state === "ok" ? `${trips.length} trajets` : "Trajets"}</h2>
          <span className="live"><i className="live__dot" />live</span>
        </div>

        {state === "error" && (
          <div className="empty">Service trips injoignable. Lance-le sur le port 8002, puis recharge.</div>
        )}
        {state === "ok" && trips.length === 0 && (
          <div className="empty">Aucun trajet pour l'instant. Clique sur "Nouveau trajet".</div>
        )}
        {state === "ok" && trips.length > 0 && (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr><th>#</th><th>Utilisateur</th><th>Vehicule</th><th>Station</th><th>Montant</th><th>Statut</th></tr>
              </thead>
              <tbody>
                {trips.map((t) => (
                  <tr key={t.id}>
                    <td className="mono">{t.id}</td>
                    <td className="mono">#{t.user_id}</td>
                    <td className="mono">{t.vehicle_id}</td>
                    <td className="mono">{t.start_station_id}</td>
                    <td className="mono">{t.price_cents != null ? (t.price_cents / 100).toFixed(2) + " EUR" : "—"}</td>
                    <td><span className={"chip chip--" + t.status}>{STATUS[t.status] || t.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <PaymentModal open={pay} onClose={() => setPay(false)} onDone={load} />
    </>
  );
}

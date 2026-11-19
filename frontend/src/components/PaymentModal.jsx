import { useState } from "react";
import { createTrip } from "../lib/api.js";
import "./PaymentModal.css";

const vehicles = [
  { id: 1, label: "BK-0001 (velo)" },
  { id: 2, label: "SC-0002 (trottinette)" },
  { id: 5, label: "SC-0005 (trottinette)" },
];
const stations = [
  { id: 1, label: "Bastille" },
  { id: 2, label: "Chatelet" },
  { id: 3, label: "Republique" },
];

export default function PaymentModal({ open, onClose, onDone }) {
  const [vehicleId, setVehicleId] = useState(1);
  const [stationId, setStationId] = useState(1);
  const [big, setBig] = useState(false); // montant eleve -> refus (demo Saga)
  const [state, setState] = useState("idle"); // idle | processing | success | error
  const [msg, setMsg] = useState("");

  if (!open) return null;
  const amount = big ? 99999 : 250;

  const pay = async () => {
    setState("processing");
    setMsg("");
    const res = await createTrip({
      vehicle_id: Number(vehicleId),
      start_station_id: Number(stationId),
      amount_cents: amount,
    });
    if (res.ok) {
      setState("success");
      setMsg(`Trajet ${res.data.trip_id} demarre.`);
      onDone && onDone();
    } else if (res.status === 402) {
      setState("error");
      setMsg("Paiement refuse, trajet annule (Saga).");
    } else {
      setState("error");
      setMsg("Service indisponible. Verifie que trips (8002) et payments (8003) tournent.");
    }
  };

  const reset = () => { setState("idle"); setMsg(""); };

  return (
    <div className="pm-overlay" onClick={onClose}>
      <div className="pm" onClick={(e) => e.stopPropagation()}>
        <button className="pm__x" onClick={onClose} aria-label="Fermer">×</button>
        <h3 className="pm__title">Demarrer un trajet</h3>

        <div className={"ccard" + (state === "processing" ? " is-processing" : "") + (state === "success" ? " is-ok" : "") + (state === "error" ? " is-ko" : "")}>
          <div className="ccard__shine" />
          <div className="ccard__row ccard__top">
            <span className="ccard__brand">CityFlow Pay</span>
            <span className="ccard__contactless">))) </span>
          </div>
          <div className="ccard__chip" />
          <div className="ccard__num">4921&nbsp;&nbsp;88••&nbsp;&nbsp;••••&nbsp;&nbsp;3014</div>
          <div className="ccard__row ccard__bottom">
            <div>
              <div className="ccard__lbl">Titulaire</div>
              <div className="ccard__val">{"Y. ZIANI"}</div>
            </div>
            <div>
              <div className="ccard__lbl">Expire</div>
              <div className="ccard__val">09/29</div>
            </div>
            <div className="ccard__amount">{(amount / 100).toFixed(2)} EUR</div>
          </div>
        </div>

        {state === "idle" && (
          <>
            <div className="pm__grid">
              <label className="field"><span>Vehicule</span>
                <select value={vehicleId} onChange={(e) => setVehicleId(e.target.value)}>
                  {vehicles.map((v) => <option key={v.id} value={v.id}>{v.label}</option>)}
                </select>
              </label>
              <label className="field"><span>Station de depart</span>
                <select value={stationId} onChange={(e) => setStationId(e.target.value)}>
                  {stations.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
                </select>
              </label>
            </div>
            <label className="pm__check">
              <input type="checkbox" checked={big} onChange={(e) => setBig(e.target.checked)} />
              Simuler un montant eleve (paiement refuse, pour demontrer la Saga)
            </label>
            <button className="btn pm__pay" onClick={pay}>Payer {(amount / 100).toFixed(2)} EUR et demarrer</button>
          </>
        )}

        {state === "processing" && <div className="pm__status">Paiement en cours...</div>}

        {state === "success" && (
          <div className="pm__result pm__result--ok">
            <div className="pm__badge">✓</div>
            <p>{msg}</p>
            <button className="btn" onClick={onClose}>Fermer</button>
          </div>
        )}

        {state === "error" && (
          <div className="pm__result pm__result--ko">
            <div className="pm__badge pm__badge--ko">!</div>
            <p>{msg}</p>
            <button className="btn" onClick={reset}>Reessayer</button>
          </div>
        )}
      </div>
    </div>
  );
}

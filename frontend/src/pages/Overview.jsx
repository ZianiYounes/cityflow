import { useState } from "react";
import { Link } from "react-router-dom";
import { MapContainer, TileLayer, CircleMarker, Popup } from "react-leaflet";
import { useAuth } from "../lib/auth.jsx";
import { can, roleLabel } from "../lib/roles.js";
import PaymentModal from "../components/PaymentModal.jsx";

const miniVehicles = [
  { id: "BK-0001", lat: 48.8532, lng: 2.3692, color: "#15A66A" },
  { id: "SC-0002", lat: 48.858, lng: 2.347, color: "#4F46E5" },
  { id: "BK-0003", lat: 48.8674, lng: 2.3636, color: "#C9820A" },
  { id: "CR-0004", lat: 48.8483, lng: 2.3958, color: "#DC3B3B" },
  { id: "SC-0005", lat: 48.8449, lng: 2.3735, color: "#15A66A" },
];

const kpis = [
  { label: "Vehicules en service", value: "1 284", delta: "+3,2 %", tone: "eco" },
  { label: "Trajets aujourd'hui", value: "8 940", delta: "+12 %", tone: "brand" },
  { label: "Batterie faible", value: "37", delta: "a recharger", tone: "warn" },
  { label: "Pannes signalees", value: "4", delta: "en direct", tone: "danger" },
];

const alerts = [
  { tone: "danger", text: "Vehicule BK-0042 en panne, quartier Bastille", time: "il y a 2 min" },
  { tone: "warn", text: "Trottinette SC-0190, batterie a 8 %", time: "il y a 5 min" },
  { tone: "brand", text: "Zone Republique en tension, 3 velos disponibles", time: "il y a 7 min" },
  { tone: "eco", text: "Rebalancing termine a Nation, +12 velos", time: "il y a 12 min" },
];

export default function Overview() {
  const { user } = useAuth();
  const roles = user?.roles || [];
  const [pay, setPay] = useState(false);
  const name = user?.email ? user.email.split("@")[0] : "equipe";

  return (
    <>
      <section className="hero">
        <div>
          <h1 className="hero__title">Bonjour, {name}</h1>
          <p className="hero__sub">Role : {roleLabel(roles[0])}. Paris en temps reel, disponibilite et incidents en direct.</p>
        </div>
        <div className="hero__actions">
          <span className="hero__live"><i />Flux temps reel actif</span>
          {can(roles, "trip.create") && <button className="btn" onClick={() => setPay(true)}>Nouveau trajet</button>}
        </div>
      </section>

      <section className="kpis">
        {kpis.map((k) => (
          <div className="kpi" key={k.label}>
            <div className="kpi__label">{k.label}</div>
            <div className="kpi__value">{k.value}</div>
            <div className={"kpi__delta kpi__delta--" + k.tone}>{k.delta}</div>
          </div>
        ))}
      </section>

      <div className="two-col">
        <section className="map-card">
          <div className="map-card__head">
            <h2>Carte de Paris</h2>
            <Link className="link" to="/carte">Ouvrir la carte</Link>
          </div>
          <div className="map-live" style={{ height: 340 }}>
            <MapContainer center={[48.8566, 2.3522]} zoom={12} scrollWheelZoom={false} style={{ height: "100%", width: "100%" }}>
              <TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              {miniVehicles.map((v) => (
                <CircleMarker key={v.id} center={[v.lat, v.lng]} radius={8}
                  pathOptions={{ color: "#fff", weight: 2, fillColor: v.color, fillOpacity: 0.95 }}>
                  <Popup>{v.id}</Popup>
                </CircleMarker>
              ))}
            </MapContainer>
          </div>
        </section>

        <section className="panel">
          <div className="panel__head">
            <h2>Alertes en direct</h2>
            <span className="live"><i className="live__dot" />live</span>
          </div>
          <ul className="alert-list">
            {alerts.map((a, i) => (
              <li className="alert-item" key={i}>
                <span className="alert-dot" style={{ background: `var(--${a.tone})` }} />
                <div>
                  <div className="alert-text">{a.text}</div>
                  <div className="alert-time">{a.time}</div>
                </div>
              </li>
            ))}
          </ul>
        </section>
      </div>

      <PaymentModal open={pay} onClose={() => setPay(false)} />
    </>
  );
}

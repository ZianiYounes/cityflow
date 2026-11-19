import { useEffect, useState } from "react";
import { MapContainer, TileLayer, CircleMarker, Marker, Polyline, Popup, useMapEvents } from "react-leaflet";
import L from "leaflet";
import { listFleet, listStations } from "../lib/api.js";

const COLORS = {
  available: "#15A66A", in_use: "#4F46E5", low_battery: "#C9820A",
  fault: "#DC3B3B", maintenance: "#64748B",
};
const STATUS = {
  available: "Disponible", in_use: "En course", low_battery: "Batterie faible",
  fault: "En panne", maintenance: "Maintenance",
};
const PREFIX = { bike: "BK", scooter: "SC", car: "CR" };
const vid = (v) => `${PREFIX[v.type] || "VH"}-${String(v.vehicle_id).padStart(4, "0")}`;
const ICON_ZOOM = 14;
const MAX_MOVERS = 12; // nb de vehicules animes sur une vraie route (limite les appels OSRM)
const OSRM = "https://router.project-osrm.org/route/v1/driving";

const SVG = {
  car: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 13l2-5a2 2 0 0 1 1.9-1.3h10.2A2 2 0 0 1 19 8l2 5"/><path d="M3 13h18v4a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H6v1a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/></svg>',
  scooter: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="18" r="2.2"/><path d="M8 18h7l2-11h2"/><path d="M15 7 6 18"/></svg>',
  bike: '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="5.5" cy="17.5" r="3.2"/><circle cx="18.5" cy="17.5" r="3.2"/><path d="M5.5 17.5 10 8h4.5l2 4"/><path d="M10 8l4 9.5"/></svg>',
};

const iconFor = (type, color) => L.divIcon({
  className: "veh-icon",
  html: `<span style="display:flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:${color};color:#fff;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.35)">${SVG[type] || SVG.bike}</span>`,
  iconSize: [30, 30], iconAnchor: [15, 15],
});

function ZoomWatcher({ onZoom }) {
  const map = useMapEvents({ zoomend: () => onZoom(map.getZoom()) });
  return null;
}

export default function MapPage() {
  const [vehicles, setVehicles] = useState([]);
  const [stations, setStations] = useState([]);
  const [total, setTotal] = useState(0);
  const [zoom, setZoom] = useState(12);
  const [selected, setSelected] = useState(null);
  const [stationInfo, setStationInfo] = useState(null);

  // Donne a un vehicule une vraie route de rues (OSRM) vers une destination proche.
  const setupRoute = (v) => {
    const bearing = Math.random() * Math.PI * 2;
    const dist = 0.012 + Math.random() * 0.012;
    const dlat = v.lat + Math.cos(bearing) * dist;
    const dlng = v.lng + Math.sin(bearing) * dist;
    fetch(`${OSRM}/${v.lng},${v.lat};${dlng},${dlat}?overview=full&geometries=geojson`)
      .then((r) => r.json())
      .then((j) => {
        const c = j?.routes?.[0]?.geometry?.coordinates;
        if (!c || c.length < 2) return;
        const route = c.map(([lng, lat]) => [lat, lng]);
        setVehicles((vs) => vs.map((x) =>
          x.vehicle_id === v.vehicle_id ? { ...x, route, idx: 0, dir: 1 } : x));
      })
      .catch(() => {});
  };

  useEffect(() => {
    listFleet({ limit: 120 })
      .then((d) => {
        setTotal(d.total);
        const items = d.items.filter((v) => v.lat && v.lng).map((v) => ({ ...v }));
        setVehicles(items);
        items.filter((v) => v.status === "in_use").slice(0, MAX_MOVERS).forEach(setupRoute);
      })
      .catch(() => setVehicles([]));
    listStations().then(setStations).catch(() => setStations([]));
  }, []);

  // Avance chaque vehicule le long de sa route (va-et-vient).
  useEffect(() => {
    const id = setInterval(() => {
      setVehicles((vs) => vs.map((v) => {
        if (!v.route || v.route.length < 2) return v;
        let dir = v.dir || 1;
        let idx = v.idx + dir * 2;
        if (idx >= v.route.length - 1) { idx = v.route.length - 1; dir = -1; }
        if (idx <= 0) { idx = 0; dir = 1; }
        const [lat, lng] = v.route[idx];
        return { ...v, idx, dir, lat, lng };
      }));
    }, 900);
    return () => clearInterval(id);
  }, []);

  const sel = vehicles.find((v) => v.vehicle_id === selected);

  const clickVehicle = (v) => {
    setSelected(v.vehicle_id);
    if (v.status === "in_use" && !v.route) setupRoute(v); // route a la demande
  };

  const nearestAvailable = (s) =>
    vehicles
      .filter((v) => v.status === "available")
      .map((v) => ({ ...v, m: Math.round(Math.hypot(v.lat - s.lat, v.lng - s.lng) * 111000) }))
      .sort((a, b) => a.m - b.m)
      .slice(0, 6);

  const showIcons = zoom >= ICON_ZOOM;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Carte de Paris</h1>
          <p>
            {total ? `${total.toLocaleString("fr-FR")} vehicules, ` : ""}{stations.length} bornes.
            Clique un vehicule pour son trajet, une borne pour les vehicules dispo.
          </p>
        </div>
        <div className="legend">
          {Object.entries(STATUS).map(([k, label]) => (
            <span key={k}><i style={{ background: COLORS[k] }} />{label}</span>
          ))}
          <span><i style={{ background: "#111827" }} />Borne</span>
        </div>
      </div>

      <section className="map-card">
        <div className="map-live">
          <MapContainer center={[48.8566, 2.3522]} zoom={12} scrollWheelZoom style={{ height: "100%", width: "100%" }}>
            <TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
            <ZoomWatcher onZoom={setZoom} />

            {stations.map((s) => (
              <CircleMarker key={"s" + s.id} center={[s.lat, s.lng]} radius={5}
                pathOptions={{ color: "#fff", weight: 1.5, fillColor: "#111827", fillOpacity: 0.9 }}
                eventHandlers={{ click: () => setStationInfo({ id: s.id, list: nearestAvailable(s) }) }}>
                <Popup>
                  <strong>{s.name}</strong><br />Capacite {s.capacity}
                  {stationInfo?.id === s.id && (
                    <div style={{ marginTop: 6 }}>
                      <em>Vehicules dispo a proximite :</em>
                      <ul style={{ margin: "4px 0 0 16px", padding: 0 }}>
                        {stationInfo.list.length
                          ? stationInfo.list.map((v) => <li key={v.vehicle_id}>{vid(v)} - {v.battery_pct}% (~{v.m} m)</li>)
                          : <li>aucun a proximite</li>}
                      </ul>
                    </div>
                  )}
                </Popup>
              </CircleMarker>
            ))}

            {/* Trajet du vehicule selectionne : sa vraie route de rues */}
            {sel && sel.route && (
              <>
                <Polyline positions={sel.route}
                  pathOptions={{ color: COLORS[sel.status] || "#4F46E5", weight: 3, opacity: 0.3, dashArray: "6" }} />
                <Polyline positions={sel.route.slice(0, sel.idx + 1)}
                  pathOptions={{ color: COLORS[sel.status] || "#4F46E5", weight: 4, opacity: 0.9 }} />
                <CircleMarker center={sel.route[0]} radius={6}
                  pathOptions={{ color: "#fff", weight: 2, fillColor: "#111827", fillOpacity: 1 }}>
                  <Popup>Depart de {vid(sel)}</Popup>
                </CircleMarker>
              </>
            )}

            {vehicles.map((v) => {
              const color = COLORS[v.status] || "#64748B";
              const popup = (
                <Popup>
                  <strong>{vid(v)}</strong><br />
                  {STATUS[v.status] || v.status} - batterie {v.battery_pct ?? 0}%
                  {v.status === "in_use" && <><br /><em>clique pour voir le trajet</em></>}
                </Popup>
              );
              const handlers = { click: () => clickVehicle(v) };
              return showIcons ? (
                <Marker key={"v" + v.vehicle_id} position={[v.lat, v.lng]} icon={iconFor(v.type, color)}
                  eventHandlers={handlers}>{popup}</Marker>
              ) : (
                <CircleMarker key={"v" + v.vehicle_id} center={[v.lat, v.lng]} radius={6}
                  pathOptions={{ color: "#fff", weight: 2, fillColor: color, fillOpacity: 0.95 }}
                  eventHandlers={handlers}>{popup}</CircleMarker>
              );
            })}
          </MapContainer>
        </div>
      </section>
    </>
  );
}

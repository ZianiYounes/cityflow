import { useEffect, useState } from "react";
import { pingService } from "../lib/api.js";

const SERVICES = [
  { key: "auth", label: "Authentification", port: 8000 },
  { key: "trips", label: "Trajets", port: 8002 },
  { key: "payments", label: "Paiements", port: 8003 },
  { key: "ai", label: "Assistant IA", port: 8006 },
];

export default function Sante() {
  const [status, setStatus] = useState({});

  useEffect(() => {
    const check = () => {
      SERVICES.forEach((s) => {
        pingService(s.key)
          .then(() => setStatus((st) => ({ ...st, [s.key]: "ok" })))
          .catch(() => setStatus((st) => ({ ...st, [s.key]: "ko" })));
      });
    };
    check();
    const id = setInterval(check, 5000);
    return () => clearInterval(id);
  }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Sante des services</h1>
          <p>Disponibilite en direct, verifiee toutes les 5 secondes.</p>
        </div>
        <span className="live"><i className="live__dot" />live</span>
      </div>

      <section className="health-grid">
        {SERVICES.map((s) => {
          const st = status[s.key] || "wait";
          return (
            <div className={"hcard hcard--" + st} key={s.key}>
              <div className="hcard__top">
                <span className="hcard__dot" />
                <span className="hcard__name">{s.label}</span>
              </div>
              <div className="hcard__status">
                {st === "ok" ? "Operationnel" : st === "ko" ? "Injoignable" : "Verification..."}
              </div>
              <div className="hcard__port">localhost:{s.port} /health</div>
            </div>
          );
        })}
      </section>
    </>
  );
}

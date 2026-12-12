import { Link } from "react-router-dom";
import "./Footer.css";

// Remplace par l'URL de ton depot GitHub.
const REPO_URL = "https://github.com/younes/cityflow";

const cols = [
  {
    title: "Plateforme",
    items: [
      { label: "Vue d'ensemble", to: "/" },
      { label: "Carte temps reel", to: "/carte" },
      { label: "Trajets", to: "/trajets" },
      { label: "Flotte", to: "/flotte" },
    ],
  },
  {
    title: "Supervision",
    items: [
      { label: "Sante des services", to: "/sante" },
      { label: "Administration", to: "/admin" },
    ],
  },
  {
    title: "Ressources",
    items: [
      { label: "Statut des services", to: "/sante" },
      { label: "API (health)", href: "/api/auth/health" },
      { label: "Code source", href: REPO_URL },
    ],
  },
];

function FLink({ item }) {
  if (item.to) return <Link className="footer__link" to={item.to}>{item.label}</Link>;
  return (
    <a className="footer__link" href={item.href} target="_blank" rel="noreferrer">
      {item.label}
    </a>
  );
}

export default function Footer() {
  const year = new Date().getFullYear();
  return (
    <footer className="footer">
      <div className="footer__inner">
        <div className="footer__brandcol">
          <div className="footer__brand">
            <span className="footer__mark">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="5.5" cy="17.5" r="3.3" /><circle cx="18.5" cy="17.5" r="3.3" />
                <path d="M5.5 17.5 10 8h4.5l2 4" /><path d="M10 8l4 9.5" />
              </svg>
            </span>
            <span className="footer__name">CityFlow</span>
          </div>
          <p className="footer__tag">La mobilite partagee de Paris, supervisee en temps reel.</p>
          <span className="footer__live"><i />Tous les services operationnels</span>
        </div>

        {cols.map((c) => (
          <div className="footer__col" key={c.title}>
            <div className="footer__coltitle">{c.title}</div>
            {c.items.map((it) => <FLink key={it.label} item={it} />)}
          </div>
        ))}
      </div>

      <div className="footer__bottom">
        <span>{year} CityFlow, projet Mastere EFREI, Paris.</span>
        <div className="footer__legal">
          <Link to="/sante">Statut</Link>
          <a href={REPO_URL} target="_blank" rel="noreferrer">GitHub</a>
        </div>
      </div>
    </footer>
  );
}

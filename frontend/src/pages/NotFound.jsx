import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="notfound">
      <div className="notfound__code">404</div>
      <h1>Page introuvable</h1>
      <p>Cette page n'existe pas ou a ete deplacee.</p>
      <Link className="btn" to="/">Retour au tableau de bord</Link>
    </div>
  );
}

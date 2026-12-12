import { Link } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import { hasAnyRole } from "../lib/roles.js";

export default function RequireRole({ roles, children }) {
  const { user } = useAuth();
  const mine = user?.roles || [];
  if (user && !hasAnyRole(mine, roles)) {
    return (
      <div className="notfound">
        <div className="notfound__code">403</div>
        <h1>Acces refuse</h1>
        <p>Cette page est reservee a un autre role.</p>
        <Link className="btn" to="/">Retour au tableau de bord</Link>
      </div>
    );
  }
  return children;
}

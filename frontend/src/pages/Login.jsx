import { useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import "./Login.css";

const BikeMark = () => (
  <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="5.5" cy="17.5" r="3.4" /><circle cx="18.5" cy="17.5" r="3.4" />
    <path d="M5.5 17.5 10 8h4.5l2 4" /><path d="M10 8l4 9.5" />
    <circle cx="15" cy="5" r="1.1" fill="currentColor" stroke="none" />
  </svg>
);

export default function Login() {
  const { token, signIn } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@cityflow.local");
  const [password, setPassword] = useState("admin");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (token) return <Navigate to="/" replace />;

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await signIn(email.trim(), password);
      // On atterrit toujours sur la Vue d'ensemble : accessible a tous les roles.
      navigate("/", { replace: true });
    } catch {
      setError("Email ou mot de passe incorrect.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login">
      <aside className="login__brand">
        <div className="login__brandtop">
          <span className="login__mark"><BikeMark /></span>
          <span className="login__name">CityFlow</span>
        </div>
        <h2>La mobilite partagee de Paris, supervisee en temps reel.</h2>
        <ul className="login__points">
          <li>Flotte, trajets et incidents en direct</li>
          <li>Alertes de panne a la seconde</li>
          <li>Assistant IA et reequilibrage automatique</li>
        </ul>
        <div className="login__foot">Plateforme interne, acces reserve aux equipes.</div>
      </aside>

      <main className="login__panel">
        <form className="login__card" onSubmit={submit}>
          <h1>Connexion</h1>
          <p className="login__sub">Accede au tableau de bord CityFlow.</p>

          <label className="field">
            <span>Email</span>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" required />
          </label>
          <label className="field">
            <span>Mot de passe</span>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required />
          </label>

          {error && <div className="login__error">{error}</div>}

          <button className="btn" type="submit" disabled={loading}>
            {loading ? "Connexion..." : "Se connecter"}
          </button>
          <div className="login__hint">Demo : admin@cityflow.local / admin</div>
        </form>
      </main>
    </div>
  );
}

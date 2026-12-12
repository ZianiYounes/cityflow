import { NavLink } from "react-router-dom";
import { useAuth } from "../lib/auth.jsx";
import { NAV, hasAnyRole, roleLabel } from "../lib/roles.js";
import "./Navbar.css";

const BikeMark = () => (
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="5.5" cy="17.5" r="3.4" />
    <circle cx="18.5" cy="17.5" r="3.4" />
    <path d="M5.5 17.5 10 8h4.5l2 4" />
    <path d="M10 8l4 9.5" />
    <circle cx="15" cy="5" r="1.1" fill="currentColor" stroke="none" />
  </svg>
);

const LogoutIcon = () => (
  <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
    <path d="M16 17l5-5-5-5M21 12H9" />
  </svg>
);

export default function Navbar() {
  const { user, signOut } = useAuth();
  const roles = user?.roles || [];
  const initials = user?.email ? user.email.slice(0, 2).toUpperCase() : "··";
  const links = NAV.filter((l) => hasAnyRole(roles, l.roles));

  return (
    <header className="nav">
      <div className="nav__inner">
        <div className="nav__brand">
          <span className="nav__mark"><BikeMark /></span>
          <span className="nav__name">CityFlow</span>
          <span className="nav__badge">PARIS</span>
        </div>

        <nav className="nav__links">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === "/"}
              className={({ isActive }) => "nav__link" + (isActive ? " is-active" : "")}
            >
              {l.label}
            </NavLink>
          ))}
        </nav>

        <div className="nav__right">
          <span className="live"><i className="live__dot" />En direct</span>
          <div className="nav__user">
            <span className="avatar">{initials}</span>
            <div className="nav__userinfo">
              <span className="nav__email">{user?.email || "..."}</span>
              <span className="nav__role">{roleLabel(roles[0])}</span>
            </div>
          </div>
          <button className="nav__logout" onClick={signOut} title="Se deconnecter" aria-label="Se deconnecter">
            <LogoutIcon />
          </button>
        </div>
      </div>
    </header>
  );
}

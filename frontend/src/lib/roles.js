// Les 4 roles metier (+ service_account technique). Le backend reste la source
// de verite (403), le front s'en sert pour montrer/cacher ce qui est permis.
export const ROLE_LABELS = {
  admin: "Admin",
  fleet_manager: "Gestion flotte",
  analyst: "Analyste",
  ops: "Terrain / Ops",
  service_account: "Service",
};

// Navigation visible par role
export const NAV = [
  { to: "/", label: "Vue d'ensemble", roles: ["admin", "fleet_manager", "analyst", "ops"] },
  { to: "/carte", label: "Carte", roles: ["admin", "fleet_manager", "analyst", "ops"] },
  { to: "/trajets", label: "Trajets", roles: ["admin", "analyst"] },
  { to: "/flotte", label: "Flotte", roles: ["admin", "fleet_manager", "ops"] },
  { to: "/sante", label: "Sante", roles: ["admin", "ops"] },
  { to: "/assistant", label: "Assistant", roles: ["admin", "fleet_manager", "analyst", "ops"] },
  { to: "/alertes", label: "Alertes", roles: ["admin", "ops", "fleet_manager"] },
  { to: "/observabilite", label: "Observabilite", roles: ["admin", "ops"] },
  { to: "/admin", label: "Admin", roles: ["admin"] },
];

// Permissions d'action (ce que chaque role peut FAIRE dans l'UI)
export const PERMS = {
  "trip.create": ["admin", "analyst", "ops", "fleet_manager"],
  "vehicle.repair": ["admin", "ops"],
  "user.manage": ["admin"],
};

export const hasAnyRole = (roles = [], allowed = []) => allowed.some((r) => roles.includes(r));
export const can = (roles = [], action) => hasAnyRole(roles, PERMS[action] || []);
export const roleLabel = (r) => ROLE_LABELS[r] || r || "—";

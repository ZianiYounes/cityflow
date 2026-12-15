import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import Protected from "./components/Protected.jsx";
import RequireRole from "./components/RequireRole.jsx";
import Login from "./pages/Login.jsx";
import NotFound from "./pages/NotFound.jsx";
import Overview from "./pages/Overview.jsx";
import MapPage from "./pages/MapPage.jsx";
import Trips from "./pages/Trips.jsx";
import Fleet from "./pages/Fleet.jsx";
import Admin from "./pages/Admin.jsx";
import Sante from "./pages/Sante.jsx";
import Assistant from "./pages/Assistant.jsx";
import Alertes from "./pages/Alertes.jsx";
import Observabilite from "./pages/Observabilite.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />

      <Route element={<Protected><Layout /></Protected>}>
        <Route path="/" element={<Overview />} />
        <Route path="/carte" element={<MapPage />} />
        <Route path="/trajets" element={<RequireRole roles={["admin", "analyst"]}><Trips /></RequireRole>} />
        <Route path="/flotte" element={<RequireRole roles={["admin", "fleet_manager", "ops"]}><Fleet /></RequireRole>} />
        <Route path="/sante" element={<RequireRole roles={["admin", "ops"]}><Sante /></RequireRole>} />
        <Route path="/assistant" element={<Assistant />} />
        <Route path="/alertes" element={<RequireRole roles={["admin", "ops", "fleet_manager"]}><Alertes /></RequireRole>} />
        <Route path="/observabilite" element={<RequireRole roles={["admin", "ops"]}><Observabilite /></RequireRole>} />
        <Route path="/admin" element={<RequireRole roles={["admin"]}><Admin /></RequireRole>} />
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}

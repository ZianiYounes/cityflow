import { createContext, useContext, useState, useEffect } from "react";
import { login as apiLogin, me as apiMe } from "./api.js";

const AuthCtx = createContext(null);
export const useAuth = () => useContext(AuthCtx);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => {
    try { return localStorage.getItem("cf_token") || null; } catch { return null; }
  });
  const [user, setUser] = useState(null);

  useEffect(() => {
    if (!token) { setUser(null); return; }
    apiMe(token)
      .then(setUser)
      .catch(() => {
        try { localStorage.removeItem("cf_token"); } catch {}
        setToken(null);
      });
  }, [token]);

  const signIn = async (email, password) => {
    const { access_token } = await apiLogin(email, password);
    try { localStorage.setItem("cf_token", access_token); } catch {}
    setToken(access_token);
  };

  const signOut = () => {
    try { localStorage.removeItem("cf_token"); } catch {}
    setToken(null);
  };

  return <AuthCtx.Provider value={{ token, user, signIn, signOut }}>{children}</AuthCtx.Provider>;
}

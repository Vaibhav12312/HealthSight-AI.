import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { authAPI } from "../services/endpoints";

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadUser = useCallback(async () => {
    const token = localStorage.getItem("hs_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const { data } = await authAPI.me();
      setUser(data);
    } catch {
      localStorage.removeItem("hs_access_token");
      localStorage.removeItem("hs_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUser();
    const onExpired = () => setUser(null);
    window.addEventListener("hs:session-expired", onExpired);
    return () => window.removeEventListener("hs:session-expired", onExpired);
  }, [loadUser]);

  const login = async (email, password) => {
    const { data } = await authAPI.login({ email, password });
    localStorage.setItem("hs_access_token", data.access);
    localStorage.setItem("hs_refresh_token", data.refresh);
    setUser(data.user);
    return data.user;
  };

  const logout = async () => {
    try {
      await authAPI.logout(localStorage.getItem("hs_refresh_token"));
    } catch {
      // ignore network error during logout
    } finally {
      localStorage.removeItem("hs_access_token");
      localStorage.removeItem("hs_refresh_token");
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, isAuthenticated: Boolean(user), login, logout, reloadUser: loadUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);

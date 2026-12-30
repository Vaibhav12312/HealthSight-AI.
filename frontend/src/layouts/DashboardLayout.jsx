import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router-dom";
import {
  Activity, AlertTriangle, BarChart3, Bell, Bot, FileText, FolderOpen,
  LayoutDashboard, LogOut, Menu, Moon, Shield, Sun, User, Users,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import { governanceAPI } from "../services/endpoints";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/patients", label: "Patients", icon: Users },
  { to: "/analytics", label: "Analytics & Quality", icon: BarChart3 },
  { to: "/assessments", label: "Risk Assessment", icon: Activity },
  { to: "/triage", label: "Emergency Triage", icon: AlertTriangle },
  { to: "/assistant", label: "AI Medical Assistant", icon: Bot },
  { to: "/documents", label: "Knowledge Docs", icon: FolderOpen },
  { to: "/reports", label: "Reports & Exports", icon: FileText },
  { to: "/admin", label: "Administration", icon: Shield, roles: ["SUPER_ADMIN", "HOSPITAL_ADMIN", "AUDITOR"] },
];

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const location = useLocation();
  const roleCode = user?.role_detail?.code || "";
  const crumb = location.pathname === "/" ? "Executive Dashboard" : location.pathname.slice(1).replaceAll("/", " / ");

  useEffect(() => {
    governanceAPI
      .notifications()
      .then((r) => setNotifications(r.data.results || []))
      .catch(() => {});
  }, [location.pathname]);

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  const markRead = async (id) => {
    try {
      await governanceAPI.markRead(id);
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    } catch {
      // ignore transient error
    }
  };

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div className="sidebar-brand">
          <Activity size={24} color="#0d9488" />
          <span>HealthSight AI</span>
        </div>
        <nav style={{ flex: 1 }} aria-label="Primary Navigation">
          {NAV_ITEMS.filter((item) => !item.roles || item.roles.includes(roleCode)).map(
            ({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
                onClick={() => setSidebarOpen(false)}
              >
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            )
          )}
        </nav>
        <div style={{ borderTop: "1px solid rgba(255,255,255,0.1)", paddingTop: 12 }}>
          <Link to="/profile" className="nav-link">
            <User size={16} />
            <span>{user?.full_name || user?.email}</span>
          </Link>
          <button
            type="button"
            onClick={logout}
            className="nav-link"
            style={{ width: "100%", border: "none", background: "none", cursor: "pointer" }}
          >
            <LogOut size={16} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <button
              type="button"
              className="btn btn-outline"
              aria-label="Toggle Menu"
              onClick={() => setSidebarOpen((o) => !o)}
            >
              <Menu size={18} />
            </button>
            <div style={{ fontSize: "0.85rem", color: "var(--text-secondary)", textTransform: "capitalize" }}>
              HealthSight AI / <strong style={{ color: "var(--text-primary)" }}>{crumb}</strong>
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 10, position: "relative" }}>
            <button
              type="button"
              className="btn btn-outline"
              aria-label="Notifications"
              onClick={() => setNotifOpen((v) => !v)}
            >
              <Bell size={16} />
              {unreadCount > 0 && <span className="badge badge-critical">{unreadCount}</span>}
            </button>

            {notifOpen && (
              <div
                className="card"
                style={{ position: "absolute", top: 48, right: 0, width: 320, maxHeight: 340, overflowY: "auto", zIndex: 50 }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                  <strong>Notifications</strong>
                  {unreadCount > 0 && (
                    <button
                      type="button"
                      className="btn btn-outline"
                      style={{ padding: "4px 8px", fontSize: "0.75rem" }}
                      onClick={() =>
                        governanceAPI
                          .markAllRead()
                          .then(() => setNotifications((p) => p.map((n) => ({ ...n, is_read: true }))))
                          .catch(() => {})
                      }
                    >
                      Mark all read
                    </button>
                  )}
                </div>
                {notifications.length === 0 ? (
                  <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem" }}>No notifications.</p>
                ) : (
                  notifications.slice(0, 8).map((n) => (
                    <div
                      key={n.id}
                      style={{
                        padding: "8px 0",
                        borderBottom: "1px solid var(--border-subtle)",
                        opacity: n.is_read ? 0.65 : 1,
                      }}
                    >
                      <div style={{ fontSize: "0.84rem", fontWeight: 700 }}>{n.title}</div>
                      <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>{n.message}</div>
                      {!n.is_read && (
                        <button
                          type="button"
                          className="btn btn-outline"
                          style={{ padding: "2px 8px", fontSize: "0.72rem", marginTop: 4 }}
                          onClick={() => markRead(n.id)}
                        >
                          Dismiss
                        </button>
                      )}
                    </div>
                  ))
                )}
              </div>
            )}

            <span className="badge badge-low">{user?.role_detail?.name || "Authenticated"}</span>
            <button type="button" className="btn btn-outline" onClick={toggleTheme} aria-label="Toggle Theme">
              {theme === "light" ? <Moon size={16} /> : <Sun size={16} />}
            </button>
          </div>
        </header>

        <main className="page-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

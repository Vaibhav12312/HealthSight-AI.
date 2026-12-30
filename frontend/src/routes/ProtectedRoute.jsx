import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function ProtectedRoute({ children, allowedRoles }) {
  const { isAuthenticated, loading, user } = useAuth();
  const location = useLocation();

  if (loading) {
    return <div style={{ padding: 40 }}><div className="skeleton" style={{ width: 280 }} /></div>;
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }
  const roleCode = user?.role_detail?.code || "";
  if (allowedRoles && !allowedRoles.includes(roleCode)) {
    return (
      <div className="page-content">
        <div className="card">
          <h2>Access Restricted</h2>
          <p>Your role ({roleCode || "Unassigned"}) is not authorized to view this module.</p>
        </div>
      </div>
    );
  }
  return children;
}

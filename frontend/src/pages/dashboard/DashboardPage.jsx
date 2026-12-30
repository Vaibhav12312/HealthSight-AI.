import { useCallback, useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import StatCard from "../../components/common/StatCard";
import StatusBadge from "../../components/common/StatusBadge";
import { analyticsAPI } from "../../services/endpoints";

const RISK_COLORS = { LOW: "#059669", MODERATE: "#d97706", HIGH: "#ea580c", CRITICAL: "#dc2626" };

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const r = await analyticsAPI.dashboard(30);
      setData(r.data);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Failed to load dashboard analytics.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) return <div className="card"><div className="skeleton" style={{ height: 140 }} /></div>;
  if (error) {
    return (
      <div className="card" role="alert">
        <p style={{ color: "#dc2626" }}>{error}</p>
        <button type="button" className="btn btn-primary" onClick={load}>Retry</button>
      </div>
    );
  }

  const kpis = data?.kpis || {};

  return (
    <div style={{ display: "grid", gap: 20 }}>
      <div className="disclaimer-banner">
        <strong>Clinical Decision-Support Platform:</strong> Analytics, risk indicators, and AI insights are informational tools requiring qualified healthcare professional review.
      </div>
      <div className="grid grid-4">
        <StatCard label="Total Patients" value={kpis.total_patients} accent="#0f62fe" />
        <StatCard label="Active Care" value={kpis.active_patients} accent="#0d9488" />
        <StatCard label="High / Critical Risk" value={kpis.high_risk_patients} accent="#dc2626" />
        <StatCard label="Emergency Escalations (30d)" value={kpis.emergency_cases} accent="#d97706" />
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3>Department Patient Distribution</h3>
          {(data?.department_statistics || []).length === 0 ? (
            <p style={{ color: "var(--text-secondary)" }}>No department data available yet.</p>
          ) : (
            <div style={{ height: 260 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.department_statistics}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="code" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="patient_count" fill="#0f62fe" name="Patients" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="critical_count" fill="#dc2626" name="Critical" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
        <div className="card">
          <h3>Simulated Risk Distribution</h3>
          {(data?.risk_distribution || []).length === 0 ? (
            <p style={{ color: "var(--text-secondary)" }}>No risk assessments recorded yet.</p>
          ) : (
            <div style={{ height: 260 }}>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data.risk_distribution} dataKey="count" nameKey="risk_category" outerRadius={90} label>
                    {data.risk_distribution.map((entry) => (
                      <Cell key={entry.risk_category} fill={RISK_COLORS[entry.risk_category] || "#64748b"} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3>Recent Audited Activity</h3>
        {(data?.recent_activities || []).length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No recent audit events recorded.</p>
        ) : (
          <div className="table-wrap">
            <table className="hs-table">
              <thead>
                <tr><th>Action</th><th>Resource</th><th>Actor</th><th>Outcome</th><th>Timestamp</th></tr>
              </thead>
              <tbody>
                {data.recent_activities.map((a) => (
                  <tr key={a.id}>
                    <td><strong>{a.action}</strong></td>
                    <td>{a.resource_type}</td>
                    <td>{a.user_email || "System"}</td>
                    <td><StatusBadge value={a.outcome} /></td>
                    <td>{new Date(a.timestamp).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

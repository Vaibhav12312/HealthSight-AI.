import { useCallback, useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import StatCard from "../../components/common/StatCard";
import { analyticsAPI, reportsAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

export default function AnalyticsPage() {
  const [trends, setTrends] = useState(null);
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { addToast } = useToast();

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const r = await analyticsAPI.populationTrends({
        start_date: startDate || undefined,
        end_date: endDate || undefined,
      });
      setTrends(r.data);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Unable to load population analytics.");
    } finally {
      setLoading(false);
    }
  }, [startDate, endDate]);

  useEffect(() => {
    load();
  }, [load]);

  const exportReport = async () => {
    try {
      await reportsAPI.analyticsReport();
      addToast("Population analytics PDF created", "success");
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Export failed", "error");
    }
  };

  const dq = trends?.data_quality?.summary || {};

  return (
    <div style={{ display: "grid", gap: 20 }}>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <h2 style={{ margin: 0 }}>Population Health & Data Quality Analytics</h2>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
          <input className="input" style={{ width: 155 }} type="date" aria-label="Start Date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
          <input className="input" style={{ width: 155 }} type="date" aria-label="End Date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
          <button type="button" className="btn btn-primary" onClick={exportReport}>Export Analytics PDF</button>
        </div>
      </div>

      {error && <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>}
      {loading ? (
        <div className="card"><div className="skeleton" style={{ height: 140 }} /></div>
      ) : (
        <>
          <div className="grid grid-4">
            <StatCard label="Data Completeness" value={`${dq.completeness_percentage ?? 0}%`} accent="#059669" />
            <StatCard label="Data Validity" value={`${dq.validity_percentage ?? 0}%`} accent="#0f62fe" />
            <StatCard label="Duplicate Flags" value={dq.duplicate_records_count ?? 0} accent="#d97706" />
            <StatCard label="Privacy Min Group" value={trends?.privacy_safeguard?.min_group_size ?? 5} subtitle="k-anonymity cell suppression" accent="#0d9488" />
          </div>

          <div className="card">
            <h3>Disease Category Distribution</h3>
            <div style={{ height: 280 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={trends?.disease_category_trends || []}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="primary_diagnosis_category" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#0d9488" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card table-wrap">
            <h3>Privacy-Preserving Age Distribution</h3>
            <table className="hs-table">
              <thead><tr><th>Age Cohort</th><th>Patient Count</th><th>Privacy Status</th></tr></thead>
              <tbody>
                {(trends?.age_distribution || []).map((row) => (
                  <tr key={row.age_group}>
                    <td>{row.age_group}</td>
                    <td>{row.suppressed ? "Suppressed" : row.count}</td>
                    <td>{row.suppressed ? row.suppression_note : "Publishable"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

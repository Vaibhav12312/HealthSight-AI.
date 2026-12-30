import { useCallback, useEffect, useState } from "react";
import { reportsAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { addToast } = useToast();

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const r = await reportsAPI.list();
      setReports(r.data.results || []);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Failed to load reports.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const runAction = async (fn, label) => {
    try {
      await fn();
      addToast(`${label} ready`, "success");
      load();
    } catch (err) {
      addToast(err.response?.data?.error?.message || `${label} failed`, "error");
    }
  };

  const download = async (r) => {
    try {
      const res = await reportsAPI.download(r.id);
      const url = URL.createObjectURL(res.data);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${r.title.replaceAll(" ", "_")}.${r.file_format.toLowerCase()}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      addToast("Download failed", "error");
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="card" style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
        <button type="button" className="btn btn-primary" onClick={() => runAction(() => reportsAPI.analyticsReport(), "Analytics PDF")}>Generate Population PDF</button>
        <button type="button" className="btn btn-teal" onClick={() => runAction(() => reportsAPI.exportCSV("patients"), "Patients CSV")}>Export Patients CSV</button>
        <button type="button" className="btn btn-outline" onClick={() => runAction(() => reportsAPI.exportCSV("assessments"), "Assessments CSV")}>Export Assessments CSV</button>
      </div>
      {error && <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>}
      <div className="card table-wrap">
        <h3>Generated Reports</h3>
        {loading ? (
          <div className="skeleton" style={{ height: 100 }} />
        ) : reports.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No reports generated yet.</p>
        ) : (
          <table className="hs-table">
            <thead><tr><th>Title</th><th>Type</th><th>Format</th><th>Created</th><th>Download</th></tr></thead>
            <tbody>
              {reports.map((r) => (
                <tr key={r.id}>
                  <td><strong>{r.title}</strong></td>
                  <td>{r.report_type}</td>
                  <td>{r.file_format}</td>
                  <td>{new Date(r.created_at).toLocaleString()}</td>
                  <td><button type="button" className="btn btn-outline" onClick={() => download(r)}>Download</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

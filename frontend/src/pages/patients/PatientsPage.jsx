import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import StatusBadge from "../../components/common/StatusBadge";
import { patientsAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";
import { useAuth } from "../../context/AuthContext";

export default function PatientsPage() {
  const [patients, setPatients] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [ordering, setOrdering] = useState("-created_at");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    date_of_birth: "",
    gender: "FEMALE",
    primary_diagnosis_category: "General Medicine",
  });
  const { addToast } = useToast();
  const { user } = useAuth();
  const isAdmin = ["SUPER_ADMIN", "HOSPITAL_ADMIN"].includes(user?.role_detail?.code || "");

  const fetchPatients = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await patientsAPI.list({
        search: search || undefined,
        status: statusFilter || undefined,
        ordering,
        page,
      });
      setPatients(data.results || []);
      setCount(data.count || 0);
      setTotalPages(data.total_pages || 1);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Failed to load patient directory.");
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter, ordering, page]);

  useEffect(() => {
    fetchPatients();
  }, [fetchPatients]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await patientsAPI.create(form);
      addToast("Patient registered successfully", "success");
      setShowModal(false);
      setForm({ first_name: "", last_name: "", date_of_birth: "", gender: "FEMALE", primary_diagnosis_category: "General Medicine" });
      fetchPatients();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Registration failed", "error");
    }
  };

  const handleArchive = async (patient) => {
    if (!window.confirm(`Archive synthetic patient record ${patient.mrn}?`)) return;
    try {
      await patientsAPI.remove(patient.id);
      addToast(`Archived ${patient.mrn}`, "success");
      fetchPatients();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Archive failed", "error");
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="card" style={{ display: "flex", flexWrap: "wrap", gap: 12, justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", gap: 10, flex: 1, minWidth: 260, flexWrap: "wrap" }}>
          <input
            className="input"
            style={{ flex: 1, minWidth: 200 }}
            placeholder="Search by MRN, name, or diagnosis..."
            value={search}
            onChange={(e) => {
              setPage(1);
              setSearch(e.target.value);
            }}
          />
          <select
            className="select"
            style={{ maxWidth: 160 }}
            value={statusFilter}
            onChange={(e) => {
              setPage(1);
              setStatusFilter(e.target.value);
            }}
          >
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="ADMITTED">Admitted</option>
            <option value="CRITICAL">Critical</option>
            <option value="DISCHARGED">Discharged</option>
          </select>
          <select className="select" style={{ maxWidth: 180 }} value={ordering} onChange={(e) => setOrdering(e.target.value)}>
            <option value="-created_at">Newest First</option>
            <option value="last_name">Name (A-Z)</option>
            <option value="date_of_birth">Age (Oldest First)</option>
          </select>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setShowModal((s) => !s)}>
          + Register Patient
        </button>
      </div>

      {showModal && (
        <form className="card grid grid-4" onSubmit={handleCreate}>
          <input className="input" required placeholder="First Name" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
          <input className="input" required placeholder="Last Name" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
          <input className="input" required type="date" value={form.date_of_birth} onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })} />
          <select className="select" value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
            <option value="FEMALE">Female</option>
            <option value="MALE">Male</option>
            <option value="OTHER">Other</option>
          </select>
          <input className="input" placeholder="Diagnosis Category" value={form.primary_diagnosis_category} onChange={(e) => setForm({ ...form, primary_diagnosis_category: e.target.value })} />
          <button type="submit" className="btn btn-teal">Save Patient</button>
        </form>
      )}

      {error && <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>}

      <div className="card table-wrap">
        {loading ? (
          <div className="skeleton" style={{ height: 120 }} />
        ) : patients.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No matching patient records found.</p>
        ) : (
          <>
            <table className="hs-table">
              <thead>
                <tr><th>MRN</th><th>Patient Name</th><th>Age / Gender</th><th>Department</th><th>Status</th><th>Latest Risk</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {patients.map((p) => (
                  <tr key={p.id}>
                    <td><strong>{p.mrn}</strong></td>
                    <td>{p.full_name}</td>
                    <td>{p.age} / {p.gender}</td>
                    <td>{p.department_name || "Unassigned"}</td>
                    <td><StatusBadge value={p.status} /></td>
                    <td>{p.latest_risk_category ? <StatusBadge value={p.latest_risk_category} /> : "--"}</td>
                    <td style={{ display: "flex", gap: 6 }}>
                      <Link to={`/patients/${p.id}`} className="btn btn-outline">Open</Link>
                      {isAdmin && (
                        <button type="button" className="btn btn-danger" onClick={() => handleArchive(p)}>Archive</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 14 }}>
              <span style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>
                Showing page {page} of {totalPages} ({count} total patients)
              </span>
              <div style={{ display: "flex", gap: 8 }}>
                <button type="button" className="btn btn-outline" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
                <button type="button" className="btn btn-outline" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)}>Next</button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

import { useEffect, useState } from "react";
import StatusBadge from "../../components/common/StatusBadge";
import { authAPI, governanceAPI } from "../../services/endpoints";

const ADMIN_TABS = ["System Status", "Users", "Roles", "Departments", "Audit Logs"];

export default function AdminPage() {
  const [tab, setTab] = useState("System Status");
  const [status, setStatus] = useState(null);
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.allSettled([
      governanceAPI.systemStatus(),
      authAPI.listUsers(),
      authAPI.listRoles(),
      authAPI.listDepartments(),
      governanceAPI.auditLogs(),
    ]).then(([st, us, rl, dp, lg]) => {
      if (st.status === "fulfilled") setStatus(st.value.data);
      if (us.status === "fulfilled") setUsers(us.value.data.results || []);
      if (rl.status === "fulfilled") setRoles(rl.value.data.results || rl.value.data || []);
      if (dp.status === "fulfilled") setDepartments(dp.value.data.results || dp.value.data || []);
      if (lg.status === "fulfilled") setLogs(lg.value.data.results || []);
      setLoading(false);
    });
  }, []);

  if (loading) return <div className="card"><div className="skeleton" style={{ height: 120 }} /></div>;

  return (
    <div className="card">
      <div className="tabs">
        {ADMIN_TABS.map((t) => (
          <button key={t} type="button" className={`tab-btn ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>{t}</button>
        ))}
      </div>

      {tab === "System Status" && (
        <div className="grid grid-4">
          {Object.entries(status?.components || {}).map(([name, info]) => (
            <div key={name} className="card">
              <div style={{ fontWeight: 700, marginBottom: 6 }}>{name}</div>
              <StatusBadge value={info.status} />
            </div>
          ))}
        </div>
      )}

      {tab === "Users" && (
        <div className="table-wrap">
          <table className="hs-table">
            <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Department</th><th>Status</th></tr></thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>{u.full_name}</td>
                  <td>{u.email}</td>
                  <td>{u.role_detail?.name || "--"}</td>
                  <td>{u.department_detail?.name || "--"}</td>
                  <td><StatusBadge value={u.is_active ? "ACTIVE" : "INACTIVE"} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "Roles" && (
        <ul>{roles.map((r) => <li key={r.id}><strong>{r.name}</strong> ({r.code}) — {r.permissions?.length || 0} permissions</li>)}</ul>
      )}

      {tab === "Departments" && (
        <ul>{departments.map((d) => <li key={d.id}><strong>{d.name}</strong> ({d.code}) — {d.location || "Main Campus"}</li>)}</ul>
      )}

      {tab === "Audit Logs" && (
        <div className="table-wrap">
          <table className="hs-table">
            <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Resource</th><th>Outcome</th></tr></thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id}>
                  <td>{new Date(l.timestamp).toLocaleString()}</td>
                  <td>{l.user_email || "System"}</td>
                  <td><strong>{l.action}</strong></td>
                  <td>{l.resource_type}</td>
                  <td><StatusBadge value={l.outcome} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

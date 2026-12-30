import { useCallback, useEffect, useState } from "react";
import StatusBadge from "../../components/common/StatusBadge";
import { documentsAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";
import { useAuth } from "../../context/AuthContext";

export default function DocumentsPage() {
  const [docs, setDocs] = useState([]);
  const [title, setTitle] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { addToast } = useToast();
  const { user } = useAuth();
  const isAdmin = ["SUPER_ADMIN", "HOSPITAL_ADMIN"].includes(user?.role_detail?.code || "");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const r = await documentsAPI.list();
      setDocs(r.data.results || []);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Failed to load documents.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const upload = async (e) => {
    e.preventDefault();
    if (!file) return;
    const fd = new FormData();
    fd.append("title", title);
    fd.append("file", file);
    try {
      await documentsAPI.upload(fd);
      addToast("Document uploaded and queued for ChromaDB indexing", "success");
      setTitle("");
      setFile(null);
      load();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Upload failed", "error");
    }
  };

  const remove = async (doc) => {
    if (!window.confirm(`Delete '${doc.title}' and purge vectors from ChromaDB?`)) return;
    try {
      await documentsAPI.remove(doc.id);
      addToast("Document deleted from PostgreSQL and ChromaDB", "success");
      load();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Deletion failed", "error");
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <form className="card" style={{ display: "flex", gap: 10, flexWrap: "wrap" }} onSubmit={upload}>
        <input className="input" style={{ flex: 1 }} required placeholder="Document Title" value={title} onChange={(e) => setTitle(e.target.value)} />
        <input className="input" style={{ maxWidth: 280 }} type="file" accept=".pdf,.txt,.csv,.docx" required onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <button type="submit" className="btn btn-primary">Upload to ChromaDB</button>
      </form>
      {error && <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>}
      <div className="card table-wrap">
        <h3>Indexed Medical Knowledge Corpus</h3>
        {loading ? (
          <div className="skeleton" style={{ height: 100 }} />
        ) : docs.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No medical reference documents indexed yet.</p>
        ) : (
          <table className="hs-table">
            <thead><tr><th>Title</th><th>Type</th><th>Chunks</th><th>Status</th><th>Actions</th></tr></thead>
            <tbody>
              {docs.map((d) => (
                <tr key={d.id}>
                  <td><strong>{d.title}</strong></td>
                  <td>{d.file_type.toUpperCase()}</td>
                  <td>{d.chunk_count}</td>
                  <td><StatusBadge value={d.ingestion_status} /></td>
                  <td style={{ display: "flex", gap: 6 }}>
                    <button type="button" className="btn btn-outline" onClick={() => documentsAPI.reindex(d.id).then(load).catch(() => addToast("Re-index failed", "error"))}>Re-index</button>
                    {isAdmin && <button type="button" className="btn btn-danger" onClick={() => remove(d)}>Delete</button>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

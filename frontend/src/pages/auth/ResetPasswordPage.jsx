import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

export default function ResetPasswordPage() {
  const [form, setForm] = useState({ uid: "", token: "", new_password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const { addToast } = useToast();
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await authAPI.confirmPasswordReset(form);
      addToast("Password updated. Please sign in.", "success");
      navigate("/login");
    } catch (err) {
      setError(err.response?.data?.error?.message || "Invalid or expired reset token.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 20, background: "var(--bg-sidebar)" }}>
      <div className="card" style={{ width: "100%", maxWidth: 420 }}>
        <h2>Set New Password</h2>
        {error && <div role="alert" style={{ color: "#dc2626", marginBottom: 10 }}>{error}</div>}
        <form onSubmit={submit} style={{ display: "grid", gap: 12 }}>
          <input className="input" required placeholder="Reset UID" value={form.uid} onChange={(e) => setForm({ ...form, uid: e.target.value })} />
          <input className="input" required placeholder="Reset Token" value={form.token} onChange={(e) => setForm({ ...form, token: e.target.value })} />
          <input className="input" type="password" minLength={10} required placeholder="New Password (min 10 chars)" value={form.new_password} onChange={(e) => setForm({ ...form, new_password: e.target.value })} />
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Updating..." : "Reset Password"}
          </button>
        </form>
        <p style={{ marginTop: 12 }}><Link to="/login">Back to Sign In</Link></p>
      </div>
    </div>
  );
}

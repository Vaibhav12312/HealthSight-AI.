import { useState } from "react";
import { Link } from "react-router-dom";
import { authAPI } from "../../services/endpoints";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setMsg("");
    setSubmitting(true);
    try {
      const { data } = await authAPI.requestPasswordReset(email);
      setMsg(data.message);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Unable to process password reset request.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 20, background: "var(--bg-sidebar)" }}>
      <div className="card" style={{ width: "100%", maxWidth: 420 }}>
        <h2>Password Recovery</h2>
        {msg && <p role="status" style={{ color: "#059669" }}>{msg}</p>}
        {error && <p role="alert" style={{ color: "#dc2626" }}>{error}</p>}
        <form onSubmit={submit} style={{ display: "grid", gap: 12 }}>
          <input className="input" type="email" required placeholder="Account email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Sending..." : "Send Reset Instructions"}
          </button>
        </form>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, fontSize: "0.84rem" }}>
          <Link to="/login">Back to Sign In</Link>
          <Link to="/reset-password">Have a reset token?</Link>
        </div>
      </div>
    </div>
  );
}

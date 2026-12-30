import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

export default function RegisterPage() {
  const [form, setForm] = useState({ first_name: "", last_name: "", email: "", password: "", role_code: "RECEPTIONIST" });
  const [error, setError] = useState("");
  const { addToast } = useToast();
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await authAPI.register(form);
      addToast("Account created. Please sign in.", "success");
      navigate("/login");
    } catch (err) {
      setError(err.response?.data?.error?.message || "Registration failed.");
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 20, background: "var(--bg-sidebar)" }}>
      <div className="card" style={{ width: "100%", maxWidth: 440 }}>
        <h1 style={{ marginTop: 0 }}>Register Staff Account</h1>
        {error && <div role="alert" style={{ color: "#dc2626", marginBottom: 10 }}>{error}</div>}
        <form onSubmit={submit} style={{ display: "grid", gap: 10 }}>
          <input className="input" placeholder="First Name" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
          <input className="input" placeholder="Last Name" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
          <input className="input" type="email" placeholder="Work Email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input className="input" type="password" placeholder="Password (min 10 chars)" minLength={10} required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <button type="submit" className="btn btn-primary">Register</button>
        </form>
        <p style={{ fontSize: "0.85rem", marginTop: 12 }}>Already registered? <Link to="/login">Sign in</Link></p>
      </div>
    </div>
  );
}

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { Activity } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";

const schema = z.object({
  email: z.string().email("Enter a valid clinical email address"),
  password: z.string().min(6, "Password is required"),
});

export default function LoginPage() {
  const { login } = useAuth();
  const { addToast } = useToast();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm({ resolver: zodResolver(schema) });

  const onSubmit = async (values) => {
    setError("");
    try {
      await login(values.email, values.password);
      addToast("Signed in to HealthSight AI", "success");
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error?.message || "Invalid credentials.");
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 20, background: "var(--bg-sidebar)" }}>
      <div className="card" style={{ width: "100%", maxWidth: 420 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 16 }}>
          <Activity size={28} color="#0d9488" />
          <div>
            <h1 style={{ margin: 0, fontSize: "1.3rem" }}>HealthSight AI</h1>
            <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Enterprise Clinical Intelligence Platform</div>
          </div>
        </div>
        {error && <div role="alert" style={{ color: "#dc2626", marginBottom: 12, fontSize: "0.88rem" }}>{error}</div>}
        <form onSubmit={handleSubmit(onSubmit)} style={{ display: "grid", gap: 12 }}>
          <div>
            <label htmlFor="email" style={{ display: "block", fontSize: "0.82rem", marginBottom: 4 }}>Email</label>
            <input id="email" type="email" className="input" placeholder="doctor@healthsight.local" {...register("email")} />
            {errors.email && <small style={{ color: "#dc2626" }}>{errors.email.message}</small>}
          </div>
          <div>
            <label htmlFor="password" style={{ display: "block", fontSize: "0.82rem", marginBottom: 4 }}>Password</label>
            <input id="password" type="password" className="input" {...register("password")} />
            {errors.password && <small style={{ color: "#dc2626" }}>{errors.password.message}</small>}
          </div>
          <button type="submit" className="btn btn-primary" disabled={isSubmitting}>
            {isSubmitting ? "Authenticating..." : "Sign In"}
          </button>
        </form>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 14, fontSize: "0.84rem" }}>
          <Link to="/register">Create account</Link>
          <Link to="/forgot-password">Forgot password?</Link>
        </div>
      </div>
    </div>
  );
}

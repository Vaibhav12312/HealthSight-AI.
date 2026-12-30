import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { authAPI } from "../../services/endpoints";

export default function ProfilePage() {
  const { user, reloadUser } = useAuth();
  const { addToast } = useToast();
  const [form, setForm] = useState({
    first_name: user?.first_name || "",
    last_name: user?.last_name || "",
    phone_number: user?.phone_number || "",
    license_number: user?.license_number || "",
  });
  const [pwForm, setPwForm] = useState({ old_password: "", new_password: "" });
  const [saving, setSaving] = useState(false);

  const save = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await authAPI.updateProfile(form);
      await reloadUser();
      addToast("Profile updated", "success");
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Failed to update profile", "error");
    } finally {
      setSaving(false);
    }
  };

  const changePassword = async (e) => {
    e.preventDefault();
    try {
      await authAPI.changePassword(pwForm);
      setPwForm({ old_password: "", new_password: "" });
      addToast("Password changed successfully", "success");
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Password change failed", "error");
    }
  };

  return (
    <div className="grid grid-2">
      <div className="card">
        <h2>Clinician & Staff Profile</h2>
        <p style={{ color: "var(--text-secondary)" }}>
          Email: <strong>{user?.email}</strong> | Role: <strong>{user?.role_detail?.name}</strong>
        </p>
        <form onSubmit={save} style={{ display: "grid", gap: 12 }}>
          <input className="input" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} placeholder="First Name" />
          <input className="input" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} placeholder="Last Name" />
          <input className="input" value={form.phone_number} onChange={(e) => setForm({ ...form, phone_number: e.target.value })} placeholder="Phone" />
          <input className="input" value={form.license_number} onChange={(e) => setForm({ ...form, license_number: e.target.value })} placeholder="License Number" />
          <button type="submit" className="btn btn-primary" disabled={saving}>
            {saving ? "Saving..." : "Save Changes"}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>Security & Password</h2>
        <form onSubmit={changePassword} style={{ display: "grid", gap: 12 }}>
          <input className="input" type="password" required placeholder="Current Password" value={pwForm.old_password} onChange={(e) => setPwForm({ ...pwForm, old_password: e.target.value })} />
          <input className="input" type="password" minLength={10} required placeholder="New Password (min 10 chars)" value={pwForm.new_password} onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })} />
          <button type="submit" className="btn btn-teal">Change Password</button>
        </form>
      </div>
    </div>
  );
}

import { useCallback, useEffect, useState } from "react";
import StatusBadge from "../../components/common/StatusBadge";
import { patientsAPI, triageAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

const LEVELS = [
  "LEVEL_1_IMMEDIATE",
  "LEVEL_2_EMERGENT",
  "LEVEL_3_URGENT",
  "LEVEL_4_LESS_URGENT",
  "LEVEL_5_NON_URGENT",
];

export default function TriagePage() {
  const [patients, setPatients] = useState([]);
  const [history, setHistory] = useState([]);
  const [overrideLevels, setOverrideLevels] = useState({});
  const [form, setForm] = useState({ patient_id: "", chief_complaint: "", symptoms: "", systolic_bp: "", oxygen_saturation: "" });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { addToast } = useToast();

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [pRes, tRes] = await Promise.all([patientsAPI.list({ page_size: 50 }), triageAPI.history()]);
      setPatients(pRes.data.results || []);
      setHistory(tRes.data.results || []);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Unable to load emergency triage data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const submit = async (e) => {
    e.preventDefault();
    try {
      await triageAPI.assess({
        patient_id: form.patient_id,
        chief_complaint: form.chief_complaint,
        symptoms: form.symptoms.split(",").map((s) => s.trim()).filter(Boolean),
        vitals: {
          ...(form.systolic_bp ? { systolic_bp: Number(form.systolic_bp) } : {}),
          ...(form.oxygen_saturation ? { oxygen_saturation: Number(form.oxygen_saturation) } : {}),
        },
      });
      addToast("Triage suggestion created (pending clinician approval)", "success");
      setForm({ patient_id: "", chief_complaint: "", symptoms: "", systolic_bp: "", oxygen_saturation: "" });
      load();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Triage submission failed", "error");
    }
  };

  const approve = async (triage) => {
    const level = overrideLevels[triage.id] || triage.algorithmic_suggestion;
    try {
      await triageAPI.approve(triage.id, level);
      addToast("Clinician triage decision recorded", "success");
      load();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Approval failed", "error");
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="disclaimer-banner">
        <strong>Triage Decision-Support:</strong> Algorithmic suggestions are strictly separated from clinician-approved triage levels and never override bedside clinical judgment.
      </div>
      {error && <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>}
      <form className="card grid grid-4" onSubmit={submit}>
        <select className="select" required value={form.patient_id} onChange={(e) => setForm({ ...form, patient_id: e.target.value })}>
          <option value="">Select Patient...</option>
          {patients.map((p) => <option key={p.id} value={p.id}>{p.mrn} - {p.full_name}</option>)}
        </select>
        <input className="input" required placeholder="Chief Complaint" value={form.chief_complaint} onChange={(e) => setForm({ ...form, chief_complaint: e.target.value })} />
        <input className="input" placeholder="Symptoms (comma-separated)" value={form.symptoms} onChange={(e) => setForm({ ...form, symptoms: e.target.value })} />
        <input className="input" type="number" placeholder="Systolic BP" value={form.systolic_bp} onChange={(e) => setForm({ ...form, systolic_bp: e.target.value })} />
        <input className="input" type="number" placeholder="SpO2 (%)" value={form.oxygen_saturation} onChange={(e) => setForm({ ...form, oxygen_saturation: e.target.value })} />
        <button type="submit" className="btn btn-danger">Run Triage Protocol</button>
      </form>

      <div className="card table-wrap">
        <h3>Emergency Triage Queue</h3>
        {loading ? (
          <div className="skeleton" style={{ height: 100 }} />
        ) : history.length === 0 ? (
          <p style={{ color: "var(--text-secondary)" }}>No triage assessments recorded.</p>
        ) : (
          <table className="hs-table">
            <thead>
              <tr><th>Patient</th><th>Complaint</th><th>Algorithmic Suggestion</th><th>Clinician Decision</th><th>Action</th></tr>
            </thead>
            <tbody>
              {history.map((t) => (
                <tr key={t.id}>
                  <td>{t.patient_mrn} - {t.patient_name}</td>
                  <td>
                    {t.chief_complaint}
                    {t.escalation_warnings?.length > 0 && (
                      <div style={{ fontSize: "0.76rem", color: "#dc2626" }}>{t.escalation_warnings[0]}</div>
                    )}
                  </td>
                  <td><StatusBadge value={t.algorithmic_suggestion} /></td>
                  <td>
                    {t.clinician_approved_level ? (
                      <StatusBadge value={t.clinician_approved_level} />
                    ) : (
                      <select
                        className="select"
                        value={overrideLevels[t.id] || t.algorithmic_suggestion}
                        onChange={(e) => setOverrideLevels({ ...overrideLevels, [t.id]: e.target.value })}
                      >
                        {LEVELS.map((lv) => <option key={lv} value={lv}>{lv.replaceAll("_", " ")}</option>)}
                      </select>
                    )}
                  </td>
                  <td>
                    {!t.clinician_approved_level && (
                      <button type="button" className="btn btn-teal" onClick={() => approve(t)}>Confirm Level</button>
                    )}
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

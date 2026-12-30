import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import StatusBadge from "../../components/common/StatusBadge";
import { assessmentsAPI, patientsAPI, recordsAPI, reportsAPI } from "../../services/endpoints";
import { useToast } from "../../context/ToastContext";

const TABS = ["Overview", "Medical History", "Vital Signs", "Assessments", "Risk Analysis", "Reports", "Activity History"];

export default function PatientProfilePage() {
  const { id } = useParams();
  const [tab, setTab] = useState("Overview");
  const [patient, setPatient] = useState(null);
  const [records, setRecords] = useState([]);
  const [allergies, setAllergies] = useState([]);
  const [medications, setMedications] = useState([]);
  const [vitals, setVitals] = useState([]);
  const [assessments, setAssessments] = useState([]);
  const [activity, setActivity] = useState([]);
  const [vitalForm, setVitalForm] = useState({ systolic_bp: "", diastolic_bp: "", heart_rate: "", oxygen_saturation: "" });
  const [error, setError] = useState("");
  const { addToast } = useToast();

  const loadAll = useCallback(async () => {
    setError("");
    try {
      const [pRes, recRes, algRes, medRes, vitRes, assRes, actRes] = await Promise.all([
        patientsAPI.get(id),
        recordsAPI.listRecords({ patient: id }),
        recordsAPI.listAllergies({ patient: id }),
        recordsAPI.listMedications({ patient: id }),
        recordsAPI.listVitals({ patient: id }),
        assessmentsAPI.list({ patient: id }),
        patientsAPI.activity(id),
      ]);
      setPatient(pRes.data);
      setRecords(recRes.data.results || []);
      setAllergies(algRes.data.results || []);
      setMedications(medRes.data.results || []);
      setVitals(vitRes.data.results || []);
      setAssessments(assRes.data.results || []);
      setActivity(actRes.data.results || []);
    } catch (err) {
      setError(err.response?.data?.error?.message || "Failed to load patient profile.");
    }
  }, [id]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const addVital = async (e) => {
    e.preventDefault();
    try {
      await recordsAPI.createVital({
        patient: id,
        recorded_at: new Date().toISOString(),
        systolic_bp: vitalForm.systolic_bp ? Number(vitalForm.systolic_bp) : null,
        diastolic_bp: vitalForm.diastolic_bp ? Number(vitalForm.diastolic_bp) : null,
        heart_rate: vitalForm.heart_rate ? Number(vitalForm.heart_rate) : null,
        oxygen_saturation: vitalForm.oxygen_saturation ? Number(vitalForm.oxygen_saturation) : null,
      });
      addToast("Vital signs recorded", "success");
      setVitalForm({ systolic_bp: "", diastolic_bp: "", heart_rate: "", oxygen_saturation: "" });
      loadAll();
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Invalid vital sign values", "error");
    }
  };

  const generateReport = async (type) => {
    try {
      if (type === "summary") await reportsAPI.patientSummary(id);
      if (type === "risk") await reportsAPI.riskReport(id);
      if (type === "triage") await reportsAPI.emergencyReport(id);
      addToast("PDF report generated (available on Reports page)", "success");
    } catch (err) {
      addToast(err.response?.data?.error?.message || "Report generation failed", "error");
    }
  };

  if (error) return <div className="card" role="alert" style={{ color: "#dc2626" }}>{error}</div>;
  if (!patient) return <div className="card"><div className="skeleton" style={{ height: 120 }} /></div>;

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
        <div>
          <h2 style={{ margin: 0 }}>{patient.full_name} <small style={{ color: "var(--text-secondary)" }}>({patient.mrn})</small></h2>
          <p style={{ margin: "6px 0 0", color: "var(--text-secondary)" }}>
            Age {patient.age} | {patient.gender} | {patient.department_name || "No Dept"} | {patient.primary_diagnosis_category}
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <StatusBadge value={patient.status} />
          <button type="button" className="btn btn-primary" onClick={() => generateReport("summary")}>Summary PDF</button>
        </div>
      </div>

      <div className="card">
        <div className="tabs">
          {TABS.map((t) => (
            <button key={t} type="button" className={`tab-btn ${tab === t ? "active" : ""}`} onClick={() => setTab(t)}>{t}</button>
          ))}
        </div>

        {tab === "Overview" && (
          <div style={{ display: "grid", gap: 16 }}>
            <div className="grid grid-2">
              <div><strong>Blood Group:</strong> {patient.blood_group}</div>
              <div><strong>BMI:</strong> {patient.bmi ?? "N/A"}</div>
              <div><strong>Smoking Status:</strong> {patient.smoking_status}</div>
              <div><strong>Primary Physician:</strong> {patient.primary_physician_name}</div>
            </div>
            <div className="grid grid-2">
              <div>
                <h4>Active Allergies</h4>
                {allergies.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>None recorded.</p> : (
                  <ul>{allergies.map((a) => <li key={a.id}><strong>{a.allergen}</strong> ({a.severity}) — {a.reaction}</li>)}</ul>
                )}
              </div>
              <div>
                <h4>Active Medications</h4>
                {medications.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>None recorded.</p> : (
                  <ul>{medications.map((m) => <li key={m.id}><strong>{m.name}</strong> {m.dosage} ({m.frequency})</li>)}</ul>
                )}
              </div>
            </div>
          </div>
        )}

        {tab === "Medical History" && (
          records.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>No medical records documented.</p> : (
            <ul>{records.map((r) => <li key={r.id}><strong>{r.record_type}:</strong> {r.diagnosis_summary} ({new Date(r.encounter_date).toLocaleDateString()})</li>)}</ul>
          )
        )}

        {tab === "Vital Signs" && (
          <div style={{ display: "grid", gap: 14 }}>
            <form onSubmit={addVital} className="grid grid-4">
              <input className="input" type="number" placeholder="Systolic BP" value={vitalForm.systolic_bp} onChange={(e) => setVitalForm({ ...vitalForm, systolic_bp: e.target.value })} />
              <input className="input" type="number" placeholder="Diastolic BP" value={vitalForm.diastolic_bp} onChange={(e) => setVitalForm({ ...vitalForm, diastolic_bp: e.target.value })} />
              <input className="input" type="number" placeholder="Heart Rate" value={vitalForm.heart_rate} onChange={(e) => setVitalForm({ ...vitalForm, heart_rate: e.target.value })} />
              <input className="input" type="number" step="0.1" placeholder="SpO2 (%)" value={vitalForm.oxygen_saturation} onChange={(e) => setVitalForm({ ...vitalForm, oxygen_saturation: e.target.value })} />
              <button type="submit" className="btn btn-teal">Record Vitals</button>
            </form>
            {vitals.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>No vital signs recorded.</p> : (
              <ul>{vitals.map((v) => <li key={v.id}>{new Date(v.recorded_at).toLocaleString()} — BP {v.systolic_bp ?? "-"}/{v.diastolic_bp ?? "-"} mmHg | HR {v.heart_rate ?? "-"} bpm | SpO2 {v.oxygen_saturation ?? "-"}%</li>)}</ul>
            )}
          </div>
        )}

        {(tab === "Assessments" || tab === "Risk Analysis") && (
          assessments.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>No risk assessments yet.</p> : (
            <div style={{ display: "grid", gap: 12 }}>
              {assessments.map((a) => (
                <div key={a.id} className="card">
                  <StatusBadge value={a.risk_category} /> <strong>Score: {a.risk_score}/100</strong>
                  <p>{a.explanation}</p>
                  <small style={{ color: "var(--text-secondary)" }}>{a.limitations}</small>
                </div>
              ))}
            </div>
          )
        )}

        {tab === "Reports" && (
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            <button type="button" className="btn btn-primary" onClick={() => generateReport("summary")}>Patient Summary PDF</button>
            <button type="button" className="btn btn-teal" onClick={() => generateReport("risk")}>Explainable Risk PDF</button>
            <button type="button" className="btn btn-danger" onClick={() => generateReport("triage")}>Emergency Triage PDF</button>
          </div>
        )}

        {tab === "Activity History" && (
          activity.length === 0 ? <p style={{ color: "var(--text-secondary)" }}>No audited events.</p> : (
            <ul>{activity.map((l) => <li key={l.id}>{l.action} by {l.user_email || "System"} at {new Date(l.timestamp).toLocaleString()}</li>)}</ul>
          )
        )}
      </div>
    </div>
  );
}

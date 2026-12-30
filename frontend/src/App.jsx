import { Suspense, lazy } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import { ToastProvider } from "./context/ToastContext";
import DashboardLayout from "./layouts/DashboardLayout";
import ProtectedRoute from "./routes/ProtectedRoute";

const LoginPage = lazy(() => import("./pages/auth/LoginPage"));
const RegisterPage = lazy(() => import("./pages/auth/RegisterPage"));
const ForgotPasswordPage = lazy(() => import("./pages/auth/ForgotPasswordPage"));
const ResetPasswordPage = lazy(() => import("./pages/auth/ResetPasswordPage"));
const ProfilePage = lazy(() => import("./pages/auth/ProfilePage"));
const DashboardPage = lazy(() => import("./pages/dashboard/DashboardPage"));
const PatientsPage = lazy(() => import("./pages/patients/PatientsPage"));
const PatientProfilePage = lazy(() => import("./pages/patients/PatientProfilePage"));
const AnalyticsPage = lazy(() => import("./pages/analytics/AnalyticsPage"));
const RiskAssessmentPage = lazy(() => import("./pages/assessments/RiskAssessmentPage"));
const TriagePage = lazy(() => import("./pages/triage/TriagePage"));
const AssistantPage = lazy(() => import("./pages/assistant/AssistantPage"));
const DocumentsPage = lazy(() => import("./pages/documents/DocumentsPage"));
const ReportsPage = lazy(() => import("./pages/reports/ReportsPage"));
const AdminPage = lazy(() => import("./pages/admin/AdminPage"));

function NotFoundPage() {
  return (
    <div style={{ minHeight: "100vh", display: "grid", placeItems: "center", padding: 24 }}>
      <div className="card" style={{ textAlign: "center", maxWidth: 420 }}>
        <h1>404 – Page Not Found</h1>
        <p style={{ color: "var(--text-secondary)" }}>The requested HealthSight AI route does not exist.</p>
        <Link to="/" className="btn btn-primary">Return to Dashboard</Link>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Suspense fallback={<div style={{ padding: 32 }}>Loading HealthSight AI...</div>}>
              <Routes>
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />
                <Route path="/forgot-password" element={<ForgotPasswordPage />} />
                <Route path="/reset-password" element={<ResetPasswordPage />} />
                <Route path="/" element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>}>
                  <Route index element={<DashboardPage />} />
                  <Route path="patients" element={<PatientsPage />} />
                  <Route path="patients/:id" element={<PatientProfilePage />} />
                  <Route path="analytics" element={<AnalyticsPage />} />
                  <Route path="assessments" element={<RiskAssessmentPage />} />
                  <Route path="triage" element={<TriagePage />} />
                  <Route path="assistant" element={<AssistantPage />} />
                  <Route path="documents" element={<DocumentsPage />} />
                  <Route path="reports" element={<ReportsPage />} />
                  <Route path="profile" element={<ProfilePage />} />
                  <Route
                    path="admin"
                    element={
                      <ProtectedRoute allowedRoles={["SUPER_ADMIN", "HOSPITAL_ADMIN", "AUDITOR"]}>
                        <AdminPage />
                      </ProtectedRoute>
                    }
                  />
                </Route>
                <Route path="*" element={<NotFoundPage />} />
              </Routes>
            </Suspense>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}

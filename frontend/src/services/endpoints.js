import api from "./api";

export const authAPI = {
  login: (payload) => api.post("/auth/login/", payload),
  register: (payload) => api.post("/auth/register/", payload),
  logout: (refresh) => api.post("/auth/logout/", { refresh }),
  me: () => api.get("/auth/me/"),
  updateProfile: (payload) => api.patch("/auth/me/", payload),
  changePassword: (payload) => api.post("/auth/password-change/", payload),
  requestPasswordReset: (email) => api.post("/auth/password-reset/", { email }),
  confirmPasswordReset: (payload) => api.post("/auth/password-reset/confirm/", payload),
  listUsers: (params) => api.get("/auth/users/", { params }),
  listRoles: () => api.get("/auth/roles/"),
  listDepartments: () => api.get("/auth/departments/"),
};

export const patientsAPI = {
  list: (params) => api.get("/patients/", { params }),
  get: (id) => api.get(`/patients/${id}/`),
  create: (payload) => api.post("/patients/", payload),
  update: (id, payload) => api.patch(`/patients/${id}/`, payload),
  remove: (id) => api.delete(`/patients/${id}/`),
  activity: (id) => api.get(`/patients/${id}/activity/`),
};

export const recordsAPI = {
  listRecords: (params) => api.get("/medical-records/", { params }),
  createRecord: (payload) => api.post("/medical-records/", payload),
  listVitals: (params) => api.get("/medical-records/vitals/", { params }),
  createVital: (payload) => api.post("/medical-records/vitals/", payload),
  listAllergies: (params) => api.get("/medical-records/allergies/", { params }),
  listMedications: (params) => api.get("/medical-records/medications/", { params }),
};

export const analyticsAPI = {
  dashboard: (days = 30) => api.get("/analytics/dashboard/", { params: { days } }),
  populationTrends: (params) => api.get("/analytics/population/trends/", { params }),
  dataQuality: () => api.get("/analytics/data-quality/"),
};

export const assessmentsAPI = {
  list: (params) => api.get("/assessments/", { params }),
  runRisk: (payload) => api.post("/assessments/risk/", payload),
};

export const triageAPI = {
  assess: (payload) => api.post("/triage/assess/", payload),
  approve: (id, level) => api.post(`/triage/${id}/approve/`, { clinician_approved_level: level }),
  history: (params) => api.get("/triage/history/", { params }),
};

export const ragAPI = {
  query: (payload) => api.post("/rag/query/", payload),
  enhancedQuery: (payload) => api.post("/rag/enhanced-query/", payload),
  history: (params) => api.get("/rag/history/", { params }),
  stats: () => api.get("/rag/stats/"),
};

export const documentsAPI = {
  list: (params) => api.get("/documents/", { params }),
  upload: (formData) =>
    api.post("/documents/upload/", formData, { headers: { "Content-Type": "multipart/form-data" } }),
  reindex: (id) => api.post(`/documents/${id}/reindex/`),
  remove: (id) => api.delete(`/documents/${id}/`),
};

export const reportsAPI = {
  list: () => api.get("/reports/"),
  patientSummary: (patient_id) => api.post("/reports/patient-summary/", { patient_id }),
  riskReport: (patient_id) => api.post("/reports/risk-report/", { patient_id }),
  emergencyReport: (patient_id) => api.post("/reports/emergency-report/", { patient_id }),
  analyticsReport: () => api.post("/reports/analytics-report/"),
  exportCSV: (export_type) => api.post("/reports/export-csv/", { export_type }),
  download: (id) => api.get(`/reports/${id}/download/`, { responseType: "blob" }),
};

export const governanceAPI = {
  auditLogs: (params) => api.get("/audit/logs/", { params }),
  notifications: () => api.get("/notifications/"),
  markRead: (id) => api.post(`/notifications/${id}/read/`),
  markAllRead: () => api.post("/notifications/mark-all-read/"),
  systemStatus: () => api.get("/system/status/"),
};

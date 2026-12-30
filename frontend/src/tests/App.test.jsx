import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import StatusBadge from "../components/common/StatusBadge";
import StatCard from "../components/common/StatCard";
import LoginPage from "../pages/auth/LoginPage";
import AssistantPage from "../pages/assistant/AssistantPage";
import ProtectedRoute from "../routes/ProtectedRoute";
import { ToastProvider } from "../context/ToastContext";
import { ragAPI } from "../services/endpoints";

const mockAuthState = {
  login: vi.fn(),
  isAuthenticated: false,
  loading: false,
  user: null,
};

vi.mock("../context/AuthContext", () => ({
  useAuth: () => mockAuthState,
}));

vi.mock("../services/endpoints", async (importOriginal) => {
  const actual = await importOriginal();
  return {
    ...actual,
    ragAPI: {
      query: vi.fn(),
      enhancedQuery: vi.fn(),
    },
  };
});

describe("HealthSight AI Frontend Verification Suite", () => {
  it("renders StatCard with KPI value", () => {
    render(<StatCard label="Total Patients" value={42} subtitle="Synthetic cohort" />);
    expect(screen.getByText("Total Patients")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
  });

  it("renders StatusBadge formatting underscores", () => {
    render(<StatusBadge value="LEVEL_1_IMMEDIATE" />);
    expect(screen.getByText("LEVEL 1 IMMEDIATE")).toBeInTheDocument();
  });

  it("validates LoginPage email input on invalid submission", async () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <LoginPage />
        </ToastProvider>
      </MemoryRouter>
    );
    fireEvent.click(screen.getByRole("button", { name: /Sign In/i }));
    await waitFor(() => {
      expect(screen.getByText(/valid clinical email/i)).toBeInTheDocument();
    });
  });

  it("redirects unauthenticated users from ProtectedRoute to /login", () => {
    mockAuthState.isAuthenticated = false;
    render(
      <MemoryRouter initialEntries={["/patients"]}>
        <Routes>
          <Route path="/login" element={<div>Login Screen</div>} />
          <Route path="/patients" element={<ProtectedRoute><div>Protected Patients</div></ProtectedRoute>} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Login Screen")).toBeInTheDocument();
  });

  it("submits RAG assistant query and renders citations & safety flags", async () => {
    ragAPI.query.mockResolvedValueOnce({
      data: {
        conversation_id: "conv-123",
        answer: "Rest 5 minutes before blood pressure measurement [1].",
        sources: [{ chunk_id: "c1", citation_index: 1, source_title: "BP Demo", section: "Sec 1", relevance_score: 0.91 }],
        safety_flags: ["SENSITIVE_DATA_MASKED"],
        disclaimer: "Informational only.",
      },
    });
    render(<AssistantPage />);
    fireEvent.change(screen.getByPlaceholderText(/ChromaDB medical knowledge/i), {
      target: { value: "How to measure blood pressure?" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Send/i }));
    await waitFor(() => {
      expect(screen.getByText(/BP Demo/i)).toBeInTheDocument();
      expect(screen.getByText(/SENSITIVE DATA MASKED/i)).toBeInTheDocument();
    });
  });
});

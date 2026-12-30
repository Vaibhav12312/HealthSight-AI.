import { useState } from "react";
import StatusBadge from "../../components/common/StatusBadge";
import { ragAPI } from "../../services/endpoints";

export default function AssistantPage() {
  const [query, setQuery] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [enhanced, setEnhanced] = useState(false);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const send = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    const submitted = query.trim();
    setMessages((prev) => [...prev, { role: "user", text: submitted }]);
    setLoading(true);
    try {
      const payload = { query: submitted, ...(conversationId ? { conversation_id: conversationId } : {}) };
      const { data } = enhanced ? await ragAPI.enhancedQuery(payload) : await ragAPI.query(payload);
      if (data.conversation_id) setConversationId(data.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          sources: data.sources || [],
          flags: data.safety_flags || [],
          disclaimer: data.disclaimer,
        },
      ]);
      setQuery("");
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: "Unable to query ChromaDB knowledge assistant right now." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <div className="disclaimer-banner">
        <strong>Informational RAG Assistant (ChromaDB):</strong> Responses synthesize retrieved reference documents only and require qualified clinical judgment. Never use for autonomous diagnosis or prescribing.
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.88rem" }}>
          <input type="checkbox" checked={enhanced} onChange={(e) => setEnhanced(e.target.checked)} />
          Enhanced Multi-Document Retrieval
        </label>
        <button
          type="button"
          className="btn btn-outline"
          onClick={() => {
            setConversationId(null);
            setMessages([]);
          }}
        >
          New Conversation
        </button>
      </div>
      <div className="card" style={{ minHeight: 340, display: "flex", flexDirection: "column", gap: 14 }}>
        {messages.length === 0 && (
          <p style={{ color: "var(--text-secondary)" }}>
            Ask a question against the indexed medical knowledge base (e.g., blood pressure measurement fundamentals or sepsis triage awareness).
          </p>
        )}
        {messages.map((m, idx) => (
          <div key={idx} style={{ padding: 14, borderRadius: 10, background: m.role === "user" ? "rgba(15,98,254,0.1)" : "var(--bg-app)" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
              <strong>{m.role === "user" ? "Clinician Query" : "HealthSight AI"}</strong>
              {m.flags?.length > 0 && (
                <div style={{ display: "flex", gap: 6 }}>
                  {m.flags.map((f) => <StatusBadge key={f} value={f} />)}
                </div>
              )}
            </div>
            <p style={{ whiteSpace: "pre-wrap" }}>{m.text}</p>
            {m.sources?.length > 0 && (
              <div style={{ fontSize: "0.82rem", color: "var(--text-secondary)" }}>
                <strong>Citations:</strong>
                <ul>
                  {m.sources.map((s) => (
                    <li key={s.chunk_id}>[{s.citation_index}] {s.source_title} ({s.section}) — Relevance: {s.relevance_score}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
        {loading && <div className="skeleton" />}
      </div>
      <form onSubmit={send} style={{ display: "flex", gap: 10 }}>
        <input className="input" placeholder="Ask the ChromaDB medical knowledge assistant..." value={query} onChange={(e) => setQuery(e.target.value)} />
        <button type="submit" className="btn btn-primary" disabled={loading}>Send</button>
      </form>
    </div>
  );
}

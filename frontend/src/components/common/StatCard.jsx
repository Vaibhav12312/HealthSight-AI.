export default function StatCard({ label, value, subtitle, accent = "var(--brand-blue)" }) {
  return (
    <div className="card" style={{ borderTop: `3px solid ${accent}` }}>
      <div style={{ fontSize: "0.78rem", color: "var(--text-secondary)", fontWeight: 600, textTransform: "uppercase" }}>
        {label}
      </div>
      <div style={{ fontSize: "1.85rem", fontWeight: 800, margin: "8px 0 4px" }}>{value ?? "--"}</div>
      {subtitle && <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>{subtitle}</div>}
    </div>
  );
}

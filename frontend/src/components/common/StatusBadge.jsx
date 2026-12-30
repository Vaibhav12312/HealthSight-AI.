export default function StatusBadge({ value }) {
  const v = String(value || "UNKNOWN");
  const norm = v.toLowerCase();
  let cls = "badge ";
  if (norm.includes("critical") || norm.includes("high") || norm.includes("failed") || norm.includes("unhealthy") || norm.includes("level_1")) {
    cls += "badge-critical";
  } else if (norm.includes("moderate") || norm.includes("pending") || norm.includes("degraded") || norm.includes("level_2") || norm.includes("level_3")) {
    cls += "badge-moderate";
  } else {
    cls += "badge-low";
  }
  return <span className={cls}>{v.replaceAll("_", " ")}</span>;
}

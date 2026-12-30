import { createContext, useCallback, useContext, useState } from "react";

const ToastContext = createContext();

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);

  const addToast = useCallback((message, type = "info") => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 4000);
  }, []);

  return (
    <ToastContext.Provider value={{ addToast }}>
      {children}
      <div style={{ position: "fixed", bottom: 20, right: 20, zIndex: 99, display: "grid", gap: 8 }}>
        {toasts.map((t) => (
          <div
            key={t.id}
            role="status"
            style={{
              padding: "12px 16px", borderRadius: 10, color: "#fff", fontSize: "0.86rem", fontWeight: 600,
              background: t.type === "error" ? "#dc2626" : t.type === "success" ? "#059669" : "#0b1f3a",
              boxShadow: "0 6px 20px rgba(0,0,0,0.2)",
            }}
          >
            {t.message}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export const useToast = () => useContext(ToastContext);

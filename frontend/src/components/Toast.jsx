import { useEffect } from "react";

export default function Toast({ message, kind = "success", onDone }) {
  useEffect(() => {
    if (!message) return;
    const t = setTimeout(() => onDone?.(), 4000);
    return () => clearTimeout(t);
  }, [message, onDone]);

  if (!message) return null;

  return (
    <div className="toast-stack">
      <div className={`toast toast-${kind}`} role="status">
        <span className="toast-icon">{kind === "error" ? "!" : "✓"}</span>
        <span>{message}</span>
      </div>
    </div>
  );
}

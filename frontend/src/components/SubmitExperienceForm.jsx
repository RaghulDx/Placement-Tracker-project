import { useState } from "react";
import api from "../api";
import Toast from "./Toast";

export default function SubmitExperienceForm({ companyId, onSubmitted }) {
  const [form, setForm] = useState({
    year: new Date().getFullYear(),
    role: "",
    outcome: "awaiting",
    rounds_summary: "",
    questions_asked: "",
    tips: "",
  });
  const [toast, setToast] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await api.post("/experiences", {
        company_id: companyId,
        ...form,
        year: form.year ? Number(form.year) : null,
      });
      setToast({ kind: "success", message: "Submitted! It will appear once an admin approves it. Thanks for sharing." });
      setForm((f) => ({ ...f, rounds_summary: "", questions_asked: "", tips: "" }));
      onSubmitted?.();
    } catch (err) {
      setToast({ kind: "error", message: err.response?.data?.detail || "Could not submit — are you logged in?" });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h3>Share your interview experience</h3>
      <div className="form-row">
        <label>
          Year
          <input type="number" value={form.year} onChange={(e) => update("year", e.target.value)} />
        </label>
        <label>
          Role
          <input value={form.role} onChange={(e) => update("role", e.target.value)} />
        </label>
        <label>
          Outcome
          <select value={form.outcome} onChange={(e) => update("outcome", e.target.value)}>
            <option value="selected">Selected</option>
            <option value="not_selected">Not selected</option>
            <option value="awaiting">Awaiting result</option>
          </select>
        </label>
      </div>
      <label>
        Summary of rounds (what happened, how long, format)
        <textarea
          value={form.rounds_summary}
          onChange={(e) => update("rounds_summary", e.target.value)}
          rows={3}
        />
      </label>
      <label>
        Questions asked (list what you remember)
        <textarea
          value={form.questions_asked}
          onChange={(e) => update("questions_asked", e.target.value)}
          rows={3}
        />
      </label>
      <label>
        Tips for juniors
        <textarea value={form.tips} onChange={(e) => update("tips", e.target.value)} rows={2} />
      </label>
      <button type="submit" className="btn-primary" disabled={submitting}>
        {submitting ? <span className="spinner" /> : "Submit for review"}
      </button>
      <Toast message={toast?.message} kind={toast?.kind} onDone={() => setToast(null)} />
    </form>
  );
}

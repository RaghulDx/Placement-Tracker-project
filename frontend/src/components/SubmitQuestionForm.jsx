import { useState } from "react";
import api from "../api";
import Toast from "./Toast";

export default function SubmitQuestionForm({ companyId, rounds, topics, onSubmitted }) {
  const [form, setForm] = useState({
    type: "mcq",
    text: "",
    options: ["", "", "", ""],
    correct_option: 0,
    explanation: "",
    difficulty: "medium",
    round_id: "",
    topic_id: "",
    year: new Date().getFullYear(),
  });
  const [toast, setToast] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  function updateOption(i, value) {
    const options = [...form.options];
    options[i] = value;
    setForm((f) => ({ ...f, options }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      const payload = {
        company_id: companyId,
        type: form.type,
        text: form.text,
        explanation: form.explanation,
        difficulty: form.difficulty,
        round_id: form.round_id ? Number(form.round_id) : null,
        topic_id: form.topic_id ? Number(form.topic_id) : null,
        year: form.year ? Number(form.year) : null,
      };
      if (form.type === "mcq") {
        payload.options = form.options.filter((o) => o.trim() !== "");
        payload.correct_option = Number(form.correct_option);
      }
      await api.post("/questions", payload);
      setToast({ kind: "success", message: "Submitted! It will appear once an admin approves it. Thanks for helping juniors." });
      setForm((f) => ({ ...f, text: "", explanation: "" }));
      onSubmitted?.();
    } catch (err) {
      setToast({ kind: "error", message: err.response?.data?.detail || "Could not submit — are you logged in?" });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h3>Submit a question you were asked</h3>
      <label>
        Type
        <select value={form.type} onChange={(e) => update("type", e.target.value)}>
          <option value="mcq">MCQ (aptitude/CS)</option>
          <option value="coding">Coding</option>
          <option value="technical">Technical interview</option>
          <option value="hr">HR interview</option>
        </select>
      </label>
      <label>
        Round
        <select value={form.round_id} onChange={(e) => update("round_id", e.target.value)}>
          <option value="">Unspecified</option>
          {rounds.map((r) => (
            <option key={r.id} value={r.id}>
              {r.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Topic
        <select value={form.topic_id} onChange={(e) => update("topic_id", e.target.value)}>
          <option value="">Unspecified</option>
          {topics.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Question
        <textarea
          required
          value={form.text}
          onChange={(e) => update("text", e.target.value)}
          rows={3}
        />
      </label>
      {form.type === "mcq" && (
        <>
          <label>Options</label>
          {form.options.map((opt, i) => (
            <div key={i} className="option-row">
              <input
                type="radio"
                name="correct"
                checked={Number(form.correct_option) === i}
                onChange={() => update("correct_option", i)}
              />
              <input
                placeholder={`Option ${i + 1}`}
                value={opt}
                onChange={(e) => updateOption(i, e.target.value)}
                required
              />
            </div>
          ))}
          <p className="muted small">Mark the radio button next to the correct option.</p>
        </>
      )}
      <label>
        Explanation / model answer (optional but helpful)
        <textarea
          value={form.explanation}
          onChange={(e) => update("explanation", e.target.value)}
          rows={2}
        />
      </label>
      <div className="form-row">
        <label>
          Difficulty
          <select value={form.difficulty} onChange={(e) => update("difficulty", e.target.value)}>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </label>
        <label>
          Year asked
          <input
            type="number"
            value={form.year}
            onChange={(e) => update("year", e.target.value)}
          />
        </label>
      </div>
      <button type="submit" className="btn-primary" disabled={submitting}>
        {submitting ? <span className="spinner" /> : "Submit for review"}
      </button>
      <Toast message={toast?.message} kind={toast?.kind} onDone={() => setToast(null)} />
    </form>
  );
}

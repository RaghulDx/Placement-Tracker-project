import { useEffect, useState } from "react";
import api from "../api";
import { useAuth } from "../context/AuthContext";

export default function AdminModeration() {
  const { user } = useAuth();
  const [pendingQuestions, setPendingQuestions] = useState([]);
  const [pendingExperiences, setPendingExperiences] = useState([]);
  const [loading, setLoading] = useState(true);

  function load() {
    setLoading(true);
    Promise.all([
      api.get("/admin/questions/pending"),
      api.get("/admin/experiences/pending"),
    ])
      .then(([q, e]) => {
        setPendingQuestions(q.data);
        setPendingExperiences(e.data);
      })
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    if (user?.role === "admin") load();
  }, [user]);

  if (!user) return <div className="container">Log in as an admin to moderate submissions.</div>;
  if (user.role !== "admin") return <div className="container">Admin access required.</div>;
  if (loading) return <div className="container">Loading...</div>;

  async function moderateQuestion(id, status) {
    await api.post(`/admin/questions/${id}/moderate`, { status });
    load();
  }
  async function moderateExperience(id, status) {
    await api.post(`/admin/experiences/${id}/moderate`, { status });
    load();
  }

  return (
    <div className="container">
      <h1>Moderation queue</h1>

      <h2>Pending questions ({pendingQuestions.length})</h2>
      {pendingQuestions.length === 0 && <p className="muted">Nothing pending.</p>}
      {pendingQuestions.map((q) => (
        <div key={q.id} className="question-card">
          <p className="muted small">
            {q.type} · company #{q.company_id} · {q.difficulty}
          </p>
          <p className="question-text">{q.text}</p>
          {q.options && (
            <ul className="options-list">
              {q.options.map((o, i) => (
                <li key={i}>
                  {i === q.correct_option ? "✓ " : ""}
                  {o}
                </li>
              ))}
            </ul>
          )}
          {q.explanation && <p className="muted small">{q.explanation}</p>}
          <div className="form-row">
            <button className="btn-primary" onClick={() => moderateQuestion(q.id, "approved")}>
              Approve
            </button>
            <button className="btn-secondary" onClick={() => moderateQuestion(q.id, "rejected")}>
              Reject
            </button>
          </div>
        </div>
      ))}

      <h2>Pending experiences ({pendingExperiences.length})</h2>
      {pendingExperiences.length === 0 && <p className="muted">Nothing pending.</p>}
      {pendingExperiences.map((e) => (
        <div key={e.id} className="experience-card">
          <p className="muted small">
            company #{e.company_id} · {e.year} · {e.role} · {e.outcome}
          </p>
          <p>{e.rounds_summary}</p>
          <p>{e.questions_asked}</p>
          <p>{e.tips}</p>
          <div className="form-row">
            <button className="btn-primary" onClick={() => moderateExperience(e.id, "approved")}>
              Approve
            </button>
            <button className="btn-secondary" onClick={() => moderateExperience(e.id, "rejected")}>
              Reject
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

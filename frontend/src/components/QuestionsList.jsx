import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../api";

const TYPE_LABEL = { mcq: "MCQ", coding: "Coding", technical: "Technical", hr: "HR" };

function QuestionCard({ q, onSeenToo }) {
  const [showAnswer, setShowAnswer] = useState(false);
  const { user } = useAuth();

  return (
    <div className="question-card">
      <div className="question-top">
        <span className={`tag tag-${q.type}`}>{TYPE_LABEL[q.type] || q.type}</span>
        <span className="tag tag-diff">{q.difficulty}</span>
        {q.source === "student" && <span className="tag tag-student">student-submitted</span>}
        {q.source === "sample" && <span className="tag tag-sample">sample / demo</span>}
        {q.year && <span className="muted small">{q.year}</span>}
      </div>
      <p className="question-text">{q.text}</p>
      {q.options && (
        <ul className="options-list">
          {q.options.map((opt, i) => (
            <li key={i}>{opt}</li>
          ))}
        </ul>
      )}
      {q.explanation && (
        <>
          <button className="link-btn small" onClick={() => setShowAnswer((s) => !s)}>
            {showAnswer ? "Hide explanation" : "Show explanation"}
          </button>
          {showAnswer && <p className="explanation">{q.explanation}</p>}
        </>
      )}
      <div className="question-footer">
        <button
          className="link-btn small"
          disabled={!user}
          onClick={() => onSeenToo(q.id)}
          title={user ? "I was asked this too" : "Log in to confirm"}
        >
          I was asked this too ({q.reported_count})
        </button>
      </div>
    </div>
  );
}

export default function QuestionsList({ questions, setQuestions, rounds, topics }) {
  const [roundFilter, setRoundFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");

  async function handleSeenToo(id) {
    try {
      const res = await api.post(`/questions/${id}/seen-too`);
      setQuestions((prev) =>
        prev.map((q) => (q.id === id ? { ...q, reported_count: res.data.reported_count } : q))
      );
    } catch (e) {
      // likely "already reported" - ignore silently
    }
  }

  const filtered = questions.filter((q) => {
    if (roundFilter && String(q.round_id) !== roundFilter) return false;
    if (typeFilter && q.type !== typeFilter) return false;
    return true;
  });

  return (
    <div>
      <div className="filters">
        <select value={roundFilter} onChange={(e) => setRoundFilter(e.target.value)}>
          <option value="">All rounds</option>
          {rounds.map((r) => (
            <option key={r.id} value={r.id}>
              {r.name}
            </option>
          ))}
        </select>
        <select value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
          <option value="">All types</option>
          <option value="mcq">MCQ</option>
          <option value="coding">Coding</option>
          <option value="technical">Technical</option>
          <option value="hr">HR</option>
        </select>
      </div>
      {filtered.length === 0 && <p className="muted">No questions match these filters yet.</p>}
      <div className="question-grid stagger">
        {filtered.map((q) => (
          <QuestionCard key={q.id} q={q} onSeenToo={handleSeenToo} />
        ))}
      </div>
    </div>
  );
}

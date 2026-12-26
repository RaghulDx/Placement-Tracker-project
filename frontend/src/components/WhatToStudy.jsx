import { useAuth } from "../context/AuthContext";
import api from "../api";

export default function WhatToStudy({ topics, setTopics }) {
  const { user } = useAuth();

  async function toggle(topicId) {
    if (!user) return;
    const res = await api.post(`/topics/${topicId}/toggle`);
    setTopics((prev) =>
      prev.map((t) => (t.id === topicId ? { ...t, checked: res.data.checked } : t))
    );
  }

  if (!topics.length) return <p className="muted">No topic checklist added yet for this company.</p>;

  const checkedCount = topics.filter((t) => t.checked).length;

  return (
    <div>
      {user && (
        <p className="muted">
          Progress: {checkedCount}/{topics.length} topics checked off
        </p>
      )}
      {!user && (
        <p className="muted">Log in to save your progress on this checklist.</p>
      )}
      <ul className="topic-list stagger">
        {topics.map((t) => (
          <li key={t.id} className={t.checked ? "topic-checked" : ""}>
            <label>
              <input
                type="checkbox"
                checked={!!t.checked}
                disabled={!user}
                onChange={() => toggle(t.id)}
              />
              <span className="topic-name">{t.name}</span>
              <span className="weight-dots" title={`Importance: ${t.weight}/5`}>
                {"●".repeat(t.weight)}
                {"○".repeat(5 - t.weight)}
              </span>
            </label>
            {t.resources && <p className="muted small topic-resources">{t.resources}</p>}
          </li>
        ))}
      </ul>
    </div>
  );
}

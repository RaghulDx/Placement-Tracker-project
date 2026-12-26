export default function WhatToExpect({ rounds }) {
  if (!rounds.length) return <p className="muted">No round information added yet for this company.</p>;

  return (
    <div className="rounds-list stagger">
      {rounds.map((r, i) => (
        <div key={r.id} className="round-card">
          <div className="round-header">
            <span className="round-badge">Round {i + 1}</span>
            <h3>{r.name}</h3>
            {r.duration && <span className="muted small">{r.duration}</span>}
          </div>
          <p>{r.pattern_description}</p>
          {(r.last_verified || r.source_note) && (
            <p className="source-note">
              Last verified: {r.last_verified || "n/a"}
              {r.source_note ? ` — ${r.source_note}` : ""}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}

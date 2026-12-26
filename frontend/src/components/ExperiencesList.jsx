const OUTCOME_LABEL = {
  selected: "Selected",
  not_selected: "Not selected",
  awaiting: "Awaiting result",
};

export default function ExperiencesList({ experiences }) {
  if (!experiences.length) {
    return (
      <p className="muted">
        No experiences shared yet. Be the first to help your juniors — submit yours below.
      </p>
    );
  }

  return (
    <div className="experience-list stagger">
      {experiences.map((e) => (
        <div key={e.id} className="experience-card">
          <div className="question-top">
            {e.year && <span className="tag">{e.year}</span>}
            {e.role && <span className="tag">{e.role}</span>}
            {e.outcome && (
              <span className={`tag tag-${e.outcome === "selected" ? "student" : "diff"}`}>
                {OUTCOME_LABEL[e.outcome] || e.outcome}
              </span>
            )}
          </div>
          {e.rounds_summary && (
            <>
              <h4>Rounds</h4>
              <p>{e.rounds_summary}</p>
            </>
          )}
          {e.questions_asked && (
            <>
              <h4>Questions asked</h4>
              <p>{e.questions_asked}</p>
            </>
          )}
          {e.tips && (
            <>
              <h4>Tips</h4>
              <p>{e.tips}</p>
            </>
          )}
        </div>
      ))}
    </div>
  );
}

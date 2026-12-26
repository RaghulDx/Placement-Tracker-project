import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import { companyLogoProps, companyInitials } from "../companyLogo";

export default function Home() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");

  useEffect(() => {
    api
      .get("/companies")
      .then((res) => setCompanies(res.data))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return companies;
    return companies.filter(
      (c) => c.name.toLowerCase().includes(q) || (c.roles_hiring || "").toLowerCase().includes(q)
    );
  }, [companies, query]);

  return (
    <div className="container">
      <header className="hero hero-split fade-in-up">
        <div className="hero-copy">
          <span className="hero-eyebrow">VIT Placement Prep</span>
          <h1>
            Know what to study.
            <br />
            Know what to <u className="accent-underline">expect</u>.
          </h1>
          <p>
            Company-wise placement prep built by VIT students, for VIT students — curated
            topic checklists, exam patterns, and real "I was asked this" questions from actual
            drives.
          </p>
          <div className="stat-inline stagger">
            <div className="stat-inline-item">
              <span className="num">{companies.length}</span>
              <span className="label">Companies tracked</span>
            </div>
            <span className="stat-divider" />
            <div className="stat-inline-item">
              <span className="num">Free</span>
              <span className="label">Always, for every student</span>
            </div>
            <span className="stat-divider" />
            <div className="stat-inline-item">
              <span className="num">Crowd-sourced</span>
              <span className="label">Updated by seniors every drive</span>
            </div>
          </div>
        </div>

        <div className="hero-visual" aria-hidden="true">
          <div className="float-card float-card-1">
            <span className="company-logo" style={{ background: "#3450e0" }}>TC</span>
            <div className="float-card-text">
              <strong>TCS NQT</strong>
              <span>3 rounds · verified Dec 2026</span>
            </div>
          </div>
          <div className="float-card float-card-2">
            <span className="company-logo" style={{ background: "#7c3aed" }}>AM</span>
            <div className="float-card-text">
              <strong>Amazon SDE</strong>
              <span>"I was asked this" × 42</span>
            </div>
          </div>
          <div className="float-card float-card-3">
            <span className="check-badge">✓</span>
            <div className="float-card-text">
              <strong>DSA checklist</strong>
              <span>68% complete</span>
            </div>
          </div>
        </div>
      </header>

      <div className="section-heading fade-in-up" style={{ animationDelay: "0.1s" }}>
        <h2>Companies visiting campus</h2>
        <div className="search-box">
          <input
            type="text"
            placeholder="Search companies or roles..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </div>

      {loading && (
        <div className="card-grid">
          {Array.from({ length: 8 }).map((_, i) => (
            <div className="skeleton-card" key={i}>
              <div className="skeleton skeleton-circle" />
              <div className="skeleton skeleton-line" style={{ width: "70%" }} />
              <div className="skeleton skeleton-line" style={{ width: "45%" }} />
            </div>
          ))}
        </div>
      )}
      {!loading && filtered.length === 0 && (
        <p className="muted fade-in">No companies match "{query}".</p>
      )}

      {!loading && (
        <div className="card-grid stagger">
          {filtered.map((c) => (
            <Link to={`/company/${c.slug}`} key={c.id} className="company-card">
              <div className="company-card-top">
                <span className="company-logo" style={companyLogoProps(c.name)}>
                  {companyInitials(c.name)}
                </span>
                <h3>{c.name}</h3>
              </div>
              <p className="muted small">{c.roles_hiring}</p>
              <div className="company-card-footer">
                {c.ctc && <span className="pill">{c.ctc.split(" - ")[0].slice(0, 28)}</span>}
              </div>
            </Link>
          ))}
        </div>
      )}

      <div className="disclaimer fade-in-up">
        Patterns and sample questions on this site are based on commonly reported past drives and
        public prep resources — not leaked or guaranteed questions. Always verify against the
        official drive notification. Help improve this for juniors by submitting real questions
        and experiences once you've given an interview.
      </div>
    </div>
  );
}

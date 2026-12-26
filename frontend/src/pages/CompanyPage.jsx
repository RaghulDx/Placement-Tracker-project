import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api";
import WhatToExpect from "../components/WhatToExpect";
import WhatToStudy from "../components/WhatToStudy";
import QuestionsList from "../components/QuestionsList";
import ExperiencesList from "../components/ExperiencesList";
import SubmitQuestionForm from "../components/SubmitQuestionForm";
import SubmitExperienceForm from "../components/SubmitExperienceForm";
import { companyLogoProps, companyInitials } from "../companyLogo";

const TABS = ["What to expect", "What to study", "Questions", "Experiences", "Contribute"];

export default function CompanyPage() {
  const { slug } = useParams();
  const [company, setCompany] = useState(null);
  const [rounds, setRounds] = useState([]);
  const [topics, setTopics] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [experiences, setExperiences] = useState([]);
  const [tab, setTab] = useState(TABS[0]);
  const [loading, setLoading] = useState(true);

  const [notFound, setNotFound] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setNotFound(false);
    api
      .get(`/companies/${slug}`)
      .then(async (res) => {
        if (cancelled) return;
        const c = res.data;
        setCompany(c);
        const [rRounds, rTopics, rQuestions, rExperiences] = await Promise.all([
          api.get(`/companies/${c.id}/rounds`),
          api.get(`/companies/${c.id}/topics`),
          api.get(`/companies/${c.id}/questions`),
          api.get(`/companies/${c.id}/experiences`),
        ]);
        if (cancelled) return;
        setRounds(rRounds.data);
        setTopics(rTopics.data);
        setQuestions(rQuestions.data);
        setExperiences(rExperiences.data);
      })
      .catch(() => {
        if (!cancelled) setNotFound(true);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [slug]);

  function refreshExperiences() {
    if (company) api.get(`/companies/${company.id}/experiences`).then((r) => setExperiences(r.data));
  }
  function refreshQuestions() {
    if (company) api.get(`/companies/${company.id}/questions`).then((r) => setQuestions(r.data));
  }

  if (loading) {
    return (
      <div className="container">
        <div className="company-header">
          <div className="company-card-top">
            <div className="skeleton skeleton-circle" style={{ borderRadius: "50%" }} />
            <div className="skeleton skeleton-line" style={{ width: "280px", height: "32px" }} />
          </div>
          <div className="skeleton skeleton-line" style={{ width: "40%" }} />
          <div className="skeleton skeleton-line" style={{ width: "60%" }} />
        </div>
        <div className="tabs">
          {TABS.map((t) => (
            <span key={t} className="tab" style={{ opacity: 0.4 }}>
              {t}
            </span>
          ))}
        </div>
      </div>
    );
  }
  if (notFound || !company) return <div className="container fade-in">Company not found.</div>;

  return (
    <div className="container">
      <div className="company-header fade-in-up">
        <div className="company-card-top">
          <span className="company-logo" style={companyLogoProps(company.name)}>
            {companyInitials(company.name)}
          </span>
          <h1 style={{ margin: 0 }}>{company.name}</h1>
        </div>
        <p className="muted">{company.roles_hiring}</p>
        <p className="muted small">
          Eligibility: {company.eligibility} · CTC: {company.ctc}
        </p>
        <p>{company.about}</p>
      </div>

      <div className="tabs">
        {TABS.map((t) => (
          <button key={t} className={t === tab ? "tab active" : "tab"} onClick={() => setTab(t)}>
            {t}
          </button>
        ))}
      </div>

      <div className="tab-content" key={tab}>
        {tab === "What to expect" && <WhatToExpect rounds={rounds} />}
        {tab === "What to study" && <WhatToStudy topics={topics} setTopics={setTopics} />}
        {tab === "Questions" && (
          <QuestionsList
            questions={questions}
            setQuestions={setQuestions}
            rounds={rounds}
            topics={topics}
          />
        )}
        {tab === "Experiences" && <ExperiencesList experiences={experiences} />}
        {tab === "Contribute" && (
          <div className="contribute-grid">
            <SubmitQuestionForm
              companyId={company.id}
              rounds={rounds}
              topics={topics}
              onSubmitted={refreshQuestions}
            />
            <SubmitExperienceForm companyId={company.id} onSubmitted={refreshExperiences} />
          </div>
        )}
      </div>
    </div>
  );
}

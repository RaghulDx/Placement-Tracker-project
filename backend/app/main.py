from typing import Optional, List
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from . import models, schemas, auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="PlacementPrep API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================= Auth =================
@app.post("/api/auth/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        name=payload.name,
        email=payload.email,
        password_hash=auth.hash_password(payload.password),
        role="student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "user": user}


@app.post("/api/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = auth.create_access_token({"sub": str(user.id)})
    return {"access_token": token, "user": user}


@app.get("/api/auth/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(auth.get_current_user)):
    return user


# ================= Companies =================
@app.get("/api/companies", response_model=List[schemas.CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    return db.query(models.Company).order_by(models.Company.name).all()


@app.get("/api/companies/{slug}", response_model=schemas.CompanyOut)
def get_company(slug: str, db: Session = Depends(get_db)):
    company = db.query(models.Company).filter(models.Company.slug == slug).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


@app.post("/api/companies", response_model=schemas.CompanyOut)
def create_company(payload: schemas.CompanyCreate, db: Session = Depends(get_db),
                    admin: models.User = Depends(auth.require_admin)):
    if db.query(models.Company).filter(models.Company.slug == payload.slug).first():
        raise HTTPException(status_code=400, detail="Slug already exists")
    company = models.Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


# ================= Rounds =================
@app.get("/api/companies/{company_id}/rounds", response_model=List[schemas.RoundOut])
def list_rounds(company_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.Round)
        .filter(models.Round.company_id == company_id)
        .order_by(models.Round.order_index)
        .all()
    )


@app.post("/api/rounds", response_model=schemas.RoundOut)
def create_round(payload: schemas.RoundCreate, db: Session = Depends(get_db),
                  admin: models.User = Depends(auth.require_admin)):
    r = models.Round(**payload.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


# ================= Topics =================
@app.get("/api/companies/{company_id}/topics", response_model=List[schemas.TopicWithProgress])
def list_topics(company_id: int, db: Session = Depends(get_db),
                 user: Optional[models.User] = Depends(auth.get_current_user_optional)):
    topics = db.query(models.Topic).filter(models.Topic.company_id == company_id).order_by(models.Topic.weight.desc()).all()
    checked_ids = set()
    if user:
        checked_ids = {
            tp.topic_id for tp in db.query(models.TopicProgress)
            .filter(models.TopicProgress.user_id == user.id, models.TopicProgress.checked == True)
            .all()
        }
    out = []
    for t in topics:
        d = schemas.TopicOut.model_validate(t).model_dump()
        d["checked"] = t.id in checked_ids
        out.append(d)
    return out


@app.post("/api/topics", response_model=schemas.TopicOut)
def create_topic(payload: schemas.TopicCreate, db: Session = Depends(get_db),
                  admin: models.User = Depends(auth.require_admin)):
    t = models.Topic(**payload.model_dump())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


@app.post("/api/topics/{topic_id}/toggle")
def toggle_topic_progress(topic_id: int, db: Session = Depends(get_db),
                           user: models.User = Depends(auth.get_current_user)):
    progress = (
        db.query(models.TopicProgress)
        .filter(models.TopicProgress.user_id == user.id, models.TopicProgress.topic_id == topic_id)
        .first()
    )
    if not progress:
        progress = models.TopicProgress(user_id=user.id, topic_id=topic_id, checked=True)
        db.add(progress)
    else:
        progress.checked = not progress.checked
    db.commit()
    return {"topic_id": topic_id, "checked": progress.checked}


# ================= Questions =================
def _question_to_public(q: models.Question) -> dict:
    return schemas.QuestionPublic.model_validate(q).model_dump()


@app.get("/api/companies/{company_id}/questions", response_model=List[schemas.QuestionPublic])
def list_questions(
    company_id: int,
    round_id: Optional[int] = None,
    topic_id: Optional[int] = None,
    type: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Question).filter(
        models.Question.company_id == company_id, models.Question.status == "approved"
    )
    if round_id:
        q = q.filter(models.Question.round_id == round_id)
    if topic_id:
        q = q.filter(models.Question.topic_id == topic_id)
    if type:
        q = q.filter(models.Question.type == type)
    questions = q.order_by(models.Question.reported_count.desc(), models.Question.created_at.desc()).all()
    return questions


@app.post("/api/questions", response_model=schemas.QuestionOut)
def submit_question(payload: schemas.QuestionCreate, db: Session = Depends(get_db),
                     user: models.User = Depends(auth.get_current_user)):
    q = models.Question(**payload.model_dump(), source="student", status="pending", submitted_by=user.id)
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


@app.post("/api/questions/{question_id}/seen-too")
def mark_seen_too(question_id: int, db: Session = Depends(get_db),
                   user: models.User = Depends(auth.get_current_user)):
    existing = (
        db.query(models.QuestionReport)
        .filter(models.QuestionReport.question_id == question_id, models.QuestionReport.user_id == user.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already reported")
    db.add(models.QuestionReport(question_id=question_id, user_id=user.id))
    q = db.query(models.Question).get(question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    q.reported_count = (q.reported_count or 0) + 1
    db.commit()
    return {"question_id": question_id, "reported_count": q.reported_count}


# ================= Experiences =================
@app.get("/api/companies/{company_id}/experiences", response_model=List[schemas.ExperienceOut])
def list_experiences(company_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.Experience)
        .filter(models.Experience.company_id == company_id, models.Experience.status == "approved")
        .order_by(models.Experience.created_at.desc())
        .all()
    )


@app.post("/api/experiences", response_model=schemas.ExperienceOut)
def submit_experience(payload: schemas.ExperienceCreate, db: Session = Depends(get_db),
                       user: models.User = Depends(auth.get_current_user)):
    exp = models.Experience(**payload.model_dump(), user_id=user.id, status="pending")
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp


# ================= Admin moderation =================
@app.get("/api/admin/questions/pending", response_model=List[schemas.QuestionOut])
def pending_questions(db: Session = Depends(get_db), admin: models.User = Depends(auth.require_admin)):
    return db.query(models.Question).filter(models.Question.status == "pending").order_by(models.Question.created_at).all()


@app.post("/api/admin/questions/{question_id}/moderate", response_model=schemas.QuestionOut)
def moderate_question(question_id: int, payload: schemas.ModerationAction, db: Session = Depends(get_db),
                       admin: models.User = Depends(auth.require_admin)):
    q = db.query(models.Question).get(question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    if payload.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Invalid status")
    q.status = payload.status
    db.commit()
    db.refresh(q)
    return q


@app.get("/api/admin/experiences/pending", response_model=List[schemas.ExperienceOut])
def pending_experiences(db: Session = Depends(get_db), admin: models.User = Depends(auth.require_admin)):
    return db.query(models.Experience).filter(models.Experience.status == "pending").order_by(models.Experience.created_at).all()


@app.post("/api/admin/experiences/{experience_id}/moderate", response_model=schemas.ExperienceOut)
def moderate_experience(experience_id: int, payload: schemas.ModerationAction, db: Session = Depends(get_db),
                         admin: models.User = Depends(auth.require_admin)):
    exp = db.query(models.Experience).get(experience_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experience not found")
    if payload.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Invalid status")
    exp.status = payload.status
    db.commit()
    db.refresh(exp)
    return exp


@app.get("/api/health")
def health():
    return {"status": "ok"}

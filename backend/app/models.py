import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, ForeignKey, DateTime, JSON, UniqueConstraint
)
from sqlalchemy.orm import relationship

from .database import Base


def now():
    return datetime.datetime.utcnow()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, nullable=False, index=True)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), nullable=False, default="student")  # student | admin
    created_at = Column(DateTime, default=now)

    topic_progress = relationship("TopicProgress", back_populates="user")


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True, nullable=False)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    roles_hiring = Column(String(255), default="")
    eligibility = Column(String(255), default="")
    ctc = Column(String(120), default="")
    about = Column(Text, default="")

    rounds = relationship("Round", back_populates="company", cascade="all, delete-orphan", order_by="Round.order_index")
    topics = relationship("Topic", back_populates="company", cascade="all, delete-orphan")


class Round(Base):
    __tablename__ = "rounds"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    order_index = Column(Integer, default=0)
    name = Column(String(120), nullable=False)  # e.g. Aptitude, Coding, Technical, HR
    duration = Column(String(60), default="")
    pattern_description = Column(Text, default="")
    last_verified = Column(String(30), default="")
    source_note = Column(String(255), default="")

    company = relationship("Company", back_populates="rounds")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    round_id = Column(Integer, ForeignKey("rounds.id"), nullable=True)
    name = Column(String(150), nullable=False)
    weight = Column(Integer, default=3)  # 1-5 importance
    resources = Column(Text, default="")

    company = relationship("Company", back_populates="topics")


class TopicProgress(Base):
    __tablename__ = "topic_progress"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    checked = Column(Boolean, default=False)

    user = relationship("User", back_populates="topic_progress")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    round_id = Column(Integer, ForeignKey("rounds.id"), nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)
    type = Column(String(20), nullable=False, default="mcq")  # mcq | coding | technical | hr
    text = Column(Text, nullable=False)
    options = Column(JSON, nullable=True)  # list[str] for mcq
    correct_option = Column(Integer, nullable=True)  # index into options
    explanation = Column(Text, default="")
    difficulty = Column(String(20), default="medium")  # easy | medium | hard
    year = Column(Integer, nullable=True)
    source = Column(String(20), default="student")  # sample | curated | student
    status = Column(String(20), default="pending")  # pending | approved | rejected
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reported_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=now)


class QuestionReport(Base):
    __tablename__ = "question_reports"
    __table_args__ = (UniqueConstraint("question_id", "user_id", name="uq_question_user_report"),)

    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    year = Column(Integer, nullable=True)
    role = Column(String(120), default="")
    outcome = Column(String(30), default="")  # selected | not_selected | awaiting
    rounds_summary = Column(Text, default="")
    questions_asked = Column(Text, default="")
    tips = Column(Text, default="")
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=now)

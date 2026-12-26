import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


# ---------- Auth ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Company ----------
class CompanyCreate(BaseModel):
    name: str
    slug: str
    roles_hiring: str = ""
    eligibility: str = ""
    ctc: str = ""
    about: str = ""


class CompanyOut(CompanyCreate):
    id: int

    class Config:
        from_attributes = True


# ---------- Round ----------
class RoundCreate(BaseModel):
    company_id: int
    order_index: int = 0
    name: str
    duration: str = ""
    pattern_description: str = ""
    last_verified: str = ""
    source_note: str = ""


class RoundOut(RoundCreate):
    id: int

    class Config:
        from_attributes = True


# ---------- Topic ----------
class TopicCreate(BaseModel):
    company_id: int
    round_id: Optional[int] = None
    name: str
    weight: int = 3
    resources: str = ""


class TopicOut(TopicCreate):
    id: int

    class Config:
        from_attributes = True


class TopicWithProgress(TopicOut):
    checked: bool = False


# ---------- Question ----------
class QuestionCreate(BaseModel):
    company_id: int
    round_id: Optional[int] = None
    topic_id: Optional[int] = None
    type: str = "mcq"
    text: str
    options: Optional[List[str]] = None
    correct_option: Optional[int] = None
    explanation: str = ""
    difficulty: str = "medium"
    year: Optional[int] = None


class QuestionOut(BaseModel):
    id: int
    company_id: int
    round_id: Optional[int]
    topic_id: Optional[int]
    type: str
    text: str
    options: Optional[List[str]]
    correct_option: Optional[int]
    explanation: str
    difficulty: str
    year: Optional[int]
    source: str
    status: str
    reported_count: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True


class QuestionPublic(BaseModel):
    """Question shape returned to students (hides correct_option unless asked)."""
    id: int
    company_id: int
    round_id: Optional[int]
    topic_id: Optional[int]
    type: str
    text: str
    options: Optional[List[str]]
    explanation: str
    difficulty: str
    year: Optional[int]
    source: str
    reported_count: int

    class Config:
        from_attributes = True


class ModerationAction(BaseModel):
    status: str  # approved | rejected


# ---------- Experience ----------
class ExperienceCreate(BaseModel):
    company_id: int
    year: Optional[int] = None
    role: str = ""
    outcome: str = ""
    rounds_summary: str = ""
    questions_asked: str = ""
    tips: str = ""


class ExperienceOut(ExperienceCreate):
    id: int
    status: str
    created_at: datetime.datetime

    class Config:
        from_attributes = True

from typing import Literal
from pydantic import BaseModel, Field

class Experience(BaseModel):
    title: str | None = None
    company: str | None  = None
    responsibilities: list[str] = Field(default_factory=list)

class CandidateProfile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    summary: str | None = None

class JobDetail(BaseModel):
    title: str
    company: str | None = None
    location: str | None = None
    url: str
    description: str
    requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    salary: str | None = None
    source: str | None = None

class SearchPreferences(BaseModel):
    query: str
    location: str | None = None
    remote: bool = False
    min_salary: int | None = None

class RetrievedJob(BaseModel):
    job: JobDetail
    embedding_score: float

class JobMatch(BaseModel):
    job: JobDetail
    embedding_score: float
    llm_score: float
    final_score: float
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    explanations: str

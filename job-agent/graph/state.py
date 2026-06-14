from typing import TypedDict
from models.schemas import CandidateProfile, JobDetail, SearchPreferences, RetrievedJob, JobMatch

class AgentState(TypedDict, total=False):
    resume_path: str
    resume_text: str
    candidate_profile: CandidateProfile
    candidate_embedding: list[float]

    preferences: SearchPreferences

    raw_jobs: list[dict]
    extracted_jobs: list[JobDetail]
    retrieved_jobs: list[RetrievedJob]
    ranked_matches: list[JobMatch]

    approval_status: str
    errors: list[str]


from pypdf import PdfReader
from services.llm import llm
from services.embeddings import embed_text
from services.matching_text import resume_to_matching_text, job_to_matching_text
from services.vector_store import ensure_collection, upsert_job, search_jobs
from tools.job_tools import search_adzuna_jobs
from tools.web_tools import fetch_page_text
from models.schemas import CandidateProfile, JobDetail, RetrievedJob, JobMatch

def parse_resume_node(state):
    reader = PdfReader(state["resume_path"])
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    structured_llm = llm.with_structured_output(CandidateProfile)

    profile = structured_llm.invoke(
        f"Extract a structured candidate profile from  this resume: \n{text}"
    )
    #print(f'profile: {profile}')

    return {
        **state,
        "resume_text": text,
        "candidate_profile": profile,
    }

def embed_candidate_node(state):
    text = resume_to_matching_text(state["candidate_profile"])
    vector = embed_text(text)
    #print(f'vector: {vector}')
    return {
        **state,
        "candidate_embedding": vector,
    }

def discover_jobs_node(state):
    prefs = state["preferences"]

    jobs = search_adzuna_jobs.invoke({
        "query": prefs.query,
        "location": prefs.location,

    })

    #print(f'jobs:{jobs}')
    return {

        **state,
        "raw_jobs": jobs,
    }


def extract_jobs_node(state):
    structured_llm = llm.with_structured_output(JobDetail)
    extracted = []
    for raw in state["raw_jobs"]:
        job = structured_llm.invoke(
            f"""
            convert this job listing into structured JSON.
            
            Raw job:
            {raw}
            """
        )
        extracted.append(job)


    #print(f'extracted:{extracted}')
    return {
        **state,
        "extracted_jobs": extracted,
    }

def index_jobs_node(state):
    ensure_collection()

    for job in state["extracted_jobs"]:
        vector = embed_text(job_to_matching_text(job))
        upsert_job(job, vector)

    return state

def retrieve_jobs_node(state):
    results = search_jobs(state["candidate_embedding"], limit=20)

    retrieved = [
        RetrievedJob(
            job = JobDetail(**item["job"]),
            embedding_score=item['score']
        )
        for item in results
    ]
    #print(f'retrieved: {retrieved}')
    return {
        **state,
        "retrieved_jobs": retrieved,
    }

def rerank_jobs_node(state):
    structured_llm = llm.with_structured_output(JobMatch)
    matches = []

    for item in state["retrieved_jobs"]:
        match = structured_llm.invoke(
            f"""
            compare this candidate with this job
            
            Candidate:
            {state["candidate_profile"].model_dump_json(indent=2)}
            
            Job:
            {item.job.model_dump_json(indent=2)}
            
            Embedding score:
            {item.embedding_score}
            
            Return a realistic job match.
            Do not invent experience.
            Penalize missing required skills.
            """
        )
        matches.append(match)

    ranked = sorted(matches, key=lambda x:x.final_score, reverse=True)
    #print(f'ranked: {ranked}')
    return {
        **state,
        "ranked_matches": ranked,
    }


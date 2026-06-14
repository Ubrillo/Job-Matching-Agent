from models.schemas import CandidateProfile, JobDetail

def resume_to_matching_text(profile: CandidateProfile):
    experience =  "\n".join(
        f"{exp.title} at {exp.company}: {' '.join(exp.responsibilities)}"
        for exp in profile.experience
    )
    return f"""
        summary: {profile.summary or ""}
        skills: {", ".join(profile.skills)}
        Experience: {experience}
        Education: {" ".join(profile.education)}
    """

def job_to_matching_text(job: JobDetail) -> str:
    return f"""
        Title: {job.title}
        Company: {job.company or ""}
        Location: {job.location or ""}
        Requirements: {", ".join(job.requirements)}
        Responsibilites: {", ".join(job.responsibilities)}
        Description: {job.description}
    """


from pathlib import Path
import sys
import uuid

import pandas as pd
import streamlit as st
from langgraph.types import Command


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

from graph.workflow import build_graph
from models.schemas import SearchPreferences


RESUME_DIR = ROOT_DIR / "data" / "resumes"
RESUME_DIR.mkdir(parents=True, exist_ok=True)


@st.cache_resource
def get_graph():
    return build_graph()


def init_session_state():
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = f"run-{uuid.uuid4()}"

    if "graph_result" not in st.session_state:
        st.session_state.graph_result = None

    if "resume_path" not in st.session_state:
        st.session_state.resume_path = None


def save_uploaded_resume(uploaded_file) -> str:
    file_id = uuid.uuid4()
    safe_name = uploaded_file.name.replace(" ", "_")
    path = RESUME_DIR / f"{file_id}_{safe_name}"

    path.write_bytes(uploaded_file.getbuffer())

    return str(path)


def match_to_row(index, match):
    job = match.job

    return {
        "Rank": index + 1,
        "Title": job.title,
        "Company": job.company,
        "Location": job.location,
        "Final Score": round(match.final_score, 2),
        "Embedding Score": round(match.embedding_score, 3),
        "LLM Score": round(match.llm_score, 2),
        "URL": job.url,
    }


def run_matching(uploaded_file, query, location, country, remote):
    resume_path = save_uploaded_resume(uploaded_file)

    preferences = SearchPreferences(
        query=query,
        location=location or None,
        country=country,
        remote=remote,
    )

    graph = get_graph()

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id,
        }
    }

    result = graph.invoke(
        {
            "run_id": st.session_state.thread_id,
            "resume_path": resume_path,
            "preferences": preferences,
            "errors": [],
        },
        config=config,
    )

    st.session_state.resume_path = resume_path
    st.session_state.graph_result = result


def resume_after_approval(approved: bool):
    graph = get_graph()

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id,
        }
    }

    result = graph.invoke(
        Command(resume={"approved": approved}),
        config=config,
    )

    st.session_state.graph_result = result


def render_sidebar():
    st.sidebar.header("Search")

    uploaded_file = st.sidebar.file_uploader(
        "Upload CV",
        type=["pdf"],
    )

    query = st.sidebar.text_input(
        "Job title / keywords",
        value="data analyst",
    )

    location = st.sidebar.text_input(
        "Location",
        value="London",
    )

    country = st.sidebar.selectbox(
        "Country",
        options=["gb", "us", "ca", "au", "de", "fr"],
        index=0,
    )

    remote = st.sidebar.toggle(
        "Remote only",
        value=False,
    )

    run_button = st.sidebar.button(
        "Find matching jobs",
        type="primary",
        use_container_width=True,
    )

    if run_button:
        if uploaded_file is None:
            st.sidebar.error("Upload a PDF CV first.")
            return

        with st.spinner("Searching, embedding, filtering, and ranking jobs..."):
            run_matching(
                uploaded_file=uploaded_file,
                query=query,
                location=location,
                country=country,
                remote=remote,
            )

        st.success("Matching complete.")


def render_results(result):
    matches = result.get("ranked_matches", [])

    if not matches:
        st.info("No ranked matches yet. Upload a CV and run a search.")
        return

    rows = [match_to_row(i, match) for i, match in enumerate(matches)]
    df = pd.DataFrame(rows)

    st.subheader("Ranked Matches")
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    selected_rank = st.selectbox(
        "Review job",
        options=list(range(1, len(matches) + 1)),
        format_func=lambda rank: f"{rank}. {matches[rank - 1].job.title} - {matches[rank - 1].job.company}",
    )

    selected = matches[selected_rank - 1]
    job = selected.job

    tab1, tab2, tab3 = st.tabs(
        ["Match", "Job Details", "Application Review"]
    )

    with tab1:
        st.metric("Final score", round(selected.final_score, 2))
        st.metric("Embedding score", round(selected.embedding_score, 3))
        st.metric("LLM score", round(selected.llm_score, 2))

        st.write("Matched skills")
        st.write(selected.matched_skills)

        st.write("Missing skills")
        st.write(selected.missing_skills)

        st.write("Explanation")
        st.write(selected.explanations)

    with tab2:
        st.write("Title")
        st.write(job.title)

        st.write("Company")
        st.write(job.company)

        st.write("Location")
        st.write(job.location)

        st.write("Salary")
        st.write(job.salary)

        st.write("URL")
        st.link_button("Open job page", job.url)

        st.write("Description")
        st.write(job.description)

    # with tab3:
    #     st.warning("Applications should stay human-approved until the system is reliable.")
    #
    #     col1, col2 = st.columns(2)
    #
    #     with col1:
    #         if st.button("Approve applications", type="primary"):
    #             resume_after_approval(True)
    #             st.success("Approved and resumed graph.")
    #
    #     with col2:
    #         if st.button("Reject applications"):
    #             resume_after_approval(False)
    #             st.info("Rejected and resumed graph.")


# def render_interrupt(result):
#     interrupts = result.get("__interrupt__")
#
#     if not interrupts:
#         return False
#
#     payload = interrupts[0].value
#
#     st.subheader("Approval Required")
#     st.write(payload.get("message", "The graph is waiting for your approval."))
#
#     jobs = payload.get("jobs", [])
#     if jobs:
#         st.dataframe(pd.DataFrame(jobs), use_container_width=True)
#
#     col1, col2 = st.columns(2)
#
#     with col1:
#         if st.button("Approve", type="primary"):
#             resume_after_approval(True)
#             st.rerun()
#
#     with col2:
#         if st.button("Reject"):
#             resume_after_approval(False)
#             st.rerun()
#
#     return True


def main():
    st.set_page_config(
        page_title="AI Resume Job Matching Agent",
        layout="wide",
    )

    init_session_state()

    st.title("AI Resume Job Matching Agent")

    render_sidebar()

    result = st.session_state.graph_result

    if result is None:
        st.info("Upload your CV and search for matching jobs.")
        return

    # if render_interrupt(result):
    #     return

    render_results(result)


if __name__ == "__main__":
    main()
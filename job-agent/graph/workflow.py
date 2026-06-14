from langgraph.graph import StateGraph, START, END
from graph.state import AgentState

from graph.nodes import(
    parse_resume_node,
    embed_candidate_node,
    discover_jobs_node,
    extract_jobs_node,
    index_jobs_node,
    retrieve_jobs_node,
    rerank_jobs_node,
)

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("parse_resume", parse_resume_node)
    graph.add_node("embed_candidate", embed_candidate_node)
    graph.add_node("discover_jobs", discover_jobs_node)
    graph.add_node("extract_jobs", extract_jobs_node)
    graph.add_node("index_jobs", index_jobs_node)
    graph.add_node("retrieve_jobs", retrieve_jobs_node)
    graph.add_node("rerank_jobs", rerank_jobs_node)

    graph.add_edge(START, "parse_resume")
    graph.add_edge("parse_resume", "embed_candidate")
    graph.add_edge("embed_candidate", "discover_jobs")
    graph.add_edge("discover_jobs", "extract_jobs")
    graph.add_edge("extract_jobs", "index_jobs")
    graph.add_edge("index_jobs", "retrieve_jobs")
    graph.add_edge("retrieve_jobs", "rerank_jobs")
    graph.add_edge("rerank_jobs", END)

    return graph.compile()

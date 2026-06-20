"""
graph.py — LangGraph pipeline for JobFit AI.
Wires three sequential nodes: Extractor → Scraper → Matcher.
Both Extractor and Scraper run in parallel (they are independent),
then Matcher waits for both to complete.
"""

from __future__ import annotations
from typing import Any
from langgraph.graph import StateGraph, END
from schemas import PipelineState
from agents.extractor import run_extractor
from agents.scraper import run_scraper
from agents.matcher import run_matcher


# ─────────────────────────────────────────────────────────────────────────────
# Node wrappers (LangGraph nodes must accept and return dicts)
# ─────────────────────────────────────────────────────────────────────────────

def extractor_node(state: dict) -> dict:
    s = PipelineState(**state)
    if s.error:
        return {}
    result = run_extractor(s)
    # Propagate silent failures
    if not result.get("error") and result.get("resume_profile") is None:
        result["error"] = "Profile Extractor Agent returned no data. Check your resume file."
    return result


def scraper_node(state: dict) -> dict:
    s = PipelineState(**state)
    if s.error:
        return {}
    result = run_scraper(s)
    # Propagate silent failures
    if not result.get("error") and result.get("job_description") is None:
        result["error"] = "Job Scraper Agent returned no data. Try pasting the job description manually."
    return result


def matcher_node(state: dict) -> dict:
    s = PipelineState(**state)
    if s.error:
        return {}
    result = run_matcher(s)
    # Propagate silent failures
    if not result.get("error") and result.get("fit_report") is None:
        result["error"] = "Matcher Agent returned no report. The LLM may have timed out or returned invalid JSON."
    return result


def should_continue_after_agents(state: dict) -> str:
    """Route to matcher only if both agents succeeded."""
    if state.get("error"):
        return END
    if state.get("resume_profile") is None or state.get("job_description") is None:
        return END
    return "matcher"


# ─────────────────────────────────────────────────────────────────────────────
# Build the graph
# ─────────────────────────────────────────────────────────────────────────────

def build_graph():
    """Construct and compile the LangGraph StateGraph."""
    # Use dict as state type for LangGraph compatibility
    graph = StateGraph(dict)

    # Add nodes
    graph.add_node("extractor", extractor_node)
    graph.add_node("scraper", scraper_node)
    graph.add_node("merger", lambda state: state)   # passthrough merge point
    graph.add_node("matcher", matcher_node)

    # Entry: run extractor and scraper (sequential for simplicity — they use different I/O)
    graph.set_entry_point("extractor")
    graph.add_edge("extractor", "scraper")
    graph.add_edge("scraper", "merger")

    # Conditional: only run matcher if no errors
    graph.add_conditional_edges(
        "merger",
        should_continue_after_agents,
        {"matcher": "matcher", END: END},
    )
    graph.add_edge("matcher", END)

    return graph.compile()


# Module-level compiled graph (singleton)
_compiled_graph = None


def get_compiled_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_pipeline(
    resume_text: str,
    job_url: str = "",
    job_text_override: str = "",
) -> PipelineState:
    """
    Run the full JobFit AI pipeline.
    Returns a PipelineState with all agent outputs populated.
    """
    initial_state = {
        "resume_text": resume_text,
        "job_url": job_url,
        "job_text_override": job_text_override,
        "resume_profile": None,
        "job_description": None,
        "fit_report": None,
        "error": None,
        "scrape_method": "none",
    }

    graph = get_compiled_graph()
    final_state = graph.invoke(initial_state)
    return PipelineState(**final_state)

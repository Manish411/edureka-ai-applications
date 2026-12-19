"""Multi-Agent Consulting Workflow with Critic -> Analyst Feedback Loop (Module 8, Demo 4)."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv()

DEFAULT_QUESTION = (
    "We are planning to expand our semiconductor component sourcing. "
    "What are the major supplier risks, and what strategy should we adopt "
    "to reduce supply chain disruptions?"
)


class ConsultingState(TypedDict):
    """Shared state passed across the 4 consulting agents."""

    client_question: str
    research_notes: str
    analysis_draft: str
    critique_feedback: str
    critique_status: str      # "approve" | "revise"
    critique_score: int       # 1..10
    revision_count: int
    max_revisions: int
    history: list[dict]
    final_report: str


class CriticReview(BaseModel):
    """Structured verdict returned by the Critic Agent."""

    status: Literal["approve", "revise"] = Field(
        description="Use 'revise' if any major consulting gap exists, else 'approve'."
    )
    score: int = Field(
        ge=1,
        le=10,
        description="Overall quality and completeness score from 1 (poor) to 10 (executive-ready).",
    )
    feedback: str = Field(
        description="Specific, actionable critique explaining gaps or confirming readiness."
    )


@lru_cache(maxsize=1)
def get_default_llm() -> ChatGroq:
    """Create the shared Groq chat model from .env."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key":
        raise RuntimeError(
            "GROQ_API_KEY is missing or placeholder in .env. Copy from another demo."
        )
    return ChatGroq(
        model=os.getenv("MODEL_NAME", "openai/gpt-oss-120b"),
        api_key=api_key,
        temperature=0.2,
        max_tokens=1800,
        max_retries=6,
    )


def build_graph(llm=None):
    """Compile the 4-agent LangGraph consulting workflow with a Critic -> Analyst loop."""

    def _model():
        return llm if llm is not None else get_default_llm()

    def researcher_node(state: ConsultingState) -> dict:
        """Agent 1: Collects market intelligence and supply-chain risk evidence."""
        sys = SystemMessage(
            content=(
                "You are the Researcher Agent at a strategy consulting firm. "
                "Collect structured market intelligence and empirical evidence for the client's question. "
                "Cover: (1) geographic concentration & fab bottlenecks (foundry, packaging/OSAT, substrates), "
                "(2) geopolitical/export-control & tariff exposure, (3) lead-time volatility & single-source choke points, "
                "(4) raw-material/specialty-gas dependencies, and (5) counterfeit/quality & cyber risks. "
                "Be concise and factual (under 300 words)."
            )
        )
        out = _model().invoke([sys, HumanMessage(content=f"Client question:\n{state['client_question']}")])
        notes = str(out.content).strip()
        return {
            "research_notes": notes,
            "history": state["history"] + [
                {"agent": "Researcher Agent", "round": state["revision_count"], "summary": notes}
            ],
        }

    def analyst_node(state: ConsultingState) -> dict:
        """Agent 2: Analyses evidence and develops recommendations (and revises on Critic feedback)."""
        attempt = state["revision_count"] + 1
        if state["critique_feedback"]:
            human_text = (
                f"Client question:\n{state['client_question']}\n\n"
                f"Research summary:\n{state['research_notes'][:2000]}\n\n"
                f"Previous draft:\n{state['analysis_draft'][:3500]}\n\n"
                f"Critic feedback to fix (Revision {attempt}):\n{state['critique_feedback'][:1500]}\n\n"
                "Revise concisely (under 450 words) so every critique point is explicitly resolved."
            )
            sys_extra = "You are revising an earlier draft based on Critic feedback. Address every gap crisply."
        else:
            human_text = (
                f"Client question:\n{state['client_question']}\n\n"
                f"Research evidence:\n{state['research_notes'][:2500]}\n\n"
                "Produce an initial risk analysis and sourcing strategy."
            )
            sys_extra = (
                "Produce an initial concise analysis (150-200 words) summarizing the top supplier "
                "risks and high-level strategic recommendations."
            )

        sys = SystemMessage(
            content=(
                "You are the Analyst Agent at a strategy consulting firm. "
                "Synthesize the Researcher's evidence into clear risk categories and actionable "
                f"supply-chain mitigation recommendations. {sys_extra}"
            )
        )
        out = _model().invoke([sys, HumanMessage(content=human_text)])
        draft = str(out.content).strip()
        return {
            "analysis_draft": draft,
            "revision_count": attempt,
            "history": state["history"] + [
                {"agent": "Analyst Agent", "round": attempt, "summary": draft}
            ],
        }

    def critic_node(state: ConsultingState) -> dict:
        """Agent 3: Reviews Analyst draft for completeness/quality and decides approve vs. revise."""
        sys = SystemMessage(
            content=(
                "You are a rigorous Critic Agent (Managing Partner) reviewing the Analyst Agent's work. "
                "Check the draft against ALL 5 consulting standards:\n"
                "1) Quantified risk matrix (likelihood, impact, time horizon) across major supplier risks.\n"
                "2) Multi-sourcing & geographic diversification plan (e.g., China+1 / dual-foundry / OSAT).\n"
                "3) Inventory & contractual buffers (safety stock, VMI, long-term capacity agreements).\n"
                "4) Measurable KPIs & phased 90-day / 12-month implementation roadmap.\n"
                "5) Cost/trade-off and residual risk analysis.\n\n"
                "If ANY of these 5 items are missing, vague, or lack concrete detail, set "
                "status='revise' and list the exact missing items in feedback (under 180 words). "
                "Set status='approve' once all 5 standards are clearly met."
            )
        )
        human = HumanMessage(
            content=(
                f"Client question:\n{state['client_question']}\n\n"
                f"Revision attempt: {state['revision_count']} of {state['max_revisions'] + 1}\n\n"
                f"Analyst draft:\n{state['analysis_draft'][:4000]}"
            )
        )
        reviewer = _model().with_structured_output(CriticReview)
        review: CriticReview = reviewer.invoke([sys, human])
        return {
            "critique_status": review.status,
            "critique_score": review.score,
            "critique_feedback": review.feedback.strip(),
            "history": state["history"] + [
                {
                    "agent": "Critic Agent",
                    "round": state["revision_count"],
                    "status": review.status,
                    "score": review.score,
                    "summary": review.feedback.strip(),
                }
            ],
        }

    def report_node(state: ConsultingState) -> dict:
        """Agent 4: Produces the final client-ready executive consulting report."""
        sys = SystemMessage(
            content=(
                "You are the Report Agent at a strategy consulting firm. "
                "Format the approved analysis into a crisp, client-ready executive brief (under 550 words) "
                "with: Executive Summary, Major Supplier Risks Table, Recommended Mitigation Strategy, "
                "Phased Implementation Roadmap, and Key KPIs."
            )
        )
        human = HumanMessage(
            content=(
                f"Client question:\n{state['client_question']}\n\n"
                f"Approved analysis (after {state['revision_count']} analyst pass(es), "
                f"Critic score {state['critique_score']}/10):\n{state['analysis_draft'][:4500]}\n\n"
                f"Final Critic notes:\n{state['critique_feedback'][:800]}"
            )
        )
        out = _model().invoke([sys, human])
        report = str(out.content).strip()
        return {
            "final_report": report,
            "history": state["history"] + [
                {"agent": "Report Agent", "round": state["revision_count"], "summary": report}
            ],
        }

    def route_after_critic(state: ConsultingState) -> str:
        """Send work back to Analyst if quality is insufficient and revisions remain."""
        if state["critique_status"] == "revise" and state["revision_count"] <= state["max_revisions"]:
            return "analyst"
        return "report"

    builder = StateGraph(ConsultingState)
    builder.add_node("researcher", researcher_node)
    builder.add_node("analyst", analyst_node)
    builder.add_node("critic", critic_node)
    builder.add_node("report", report_node)

    builder.add_edge(START, "researcher")
    builder.add_edge("researcher", "analyst")
    builder.add_edge("analyst", "critic")
    builder.add_conditional_edges(
        "critic",
        route_after_critic,
        {"analyst": "analyst", "report": "report"},
    )
    builder.add_edge("report", END)

    return builder.compile()


def initial_state(question: str = DEFAULT_QUESTION, max_revisions: int | None = None) -> ConsultingState:
    """Create a clean initial state dict for a consulting workflow run."""
    limit = int(os.getenv("MAX_REVISIONS", "2")) if max_revisions is None else max_revisions
    return {
        "client_question": question.strip() or DEFAULT_QUESTION,
        "research_notes": "",
        "analysis_draft": "",
        "critique_feedback": "",
        "critique_status": "",
        "critique_score": 0,
        "revision_count": 0,
        "max_revisions": limit,
        "history": [],
        "final_report": "",
    }

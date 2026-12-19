"""Human-in-the-Loop 4-Agent Consulting Workflow (Module 8, Demo 4B).

Pipeline:
  START -> researcher -> analyst -> critic -> human_review (interrupt)
                                       ^            |
                                       | (revise)   +--> (approve) -> report -> END
"""

from __future__ import annotations

import os
from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from consulting_graph import CriticReview, DEFAULT_QUESTION, get_default_llm


class ConsultingHITLState(TypedDict):
    """Shared state for the Critic + Human-in-the-Loop consulting graph."""

    client_question: str
    research_notes: str
    analysis_draft: str
    critique_feedback: str
    critique_suggestion: str   # "approve" | "revise" (advisory from Critic)
    critique_score: int        # 1..10
    human_decision: str        # "approve" | "revise" (authoritative decision)
    human_notes: str
    revision_count: int
    history: list[dict]
    final_report: str


def build_hitl_graph(llm=None, checkpointer=None):
    """Compile the consulting graph where human approval decides revise vs. report."""

    def _model():
        return llm if llm is not None else get_default_llm()

    def researcher_node(state: ConsultingHITLState) -> dict:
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

    def analyst_node(state: ConsultingHITLState) -> dict:
        """Agent 2: Analyses evidence and revises using Critic + Human feedback."""
        attempt = state["revision_count"] + 1
        if state["critique_feedback"] or state["human_notes"]:
            human_text = (
                f"Client question:\n{state['client_question']}\n\n"
                f"Research summary:\n{state['research_notes'][:2000]}\n\n"
                f"Previous draft:\n{state['analysis_draft'][:3500]}\n\n"
                f"Critic Agent notes:\n{state['critique_feedback'][:1200]}\n\n"
                f"Human Reviewer instructions:\n{state['human_notes'][:800] or 'Address all Critic gaps.'}\n\n"
                "Revise concisely (under 450 words) so every Critic and Human requirement is resolved."
            )
            sys_extra = "You are revising an earlier draft based on Critic and Human feedback."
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

    def critic_node(state: ConsultingHITLState) -> dict:
        """Agent 3: Evaluates the Analyst draft and prepares a review for the Human Partner."""
        sys = SystemMessage(
            content=(
                "You are the Critic Agent reviewing the Analyst Agent's work before a Human Partner "
                "makes the final approve/revise decision. Check ALL 5 consulting standards:\n"
                "1) Quantified risk matrix (likelihood, impact, time horizon).\n"
                "2) Multi-sourcing & geographic diversification plan (China+1 / dual-foundry / OSAT).\n"
                "3) Inventory & contractual buffers (safety stock, VMI, long-term capacity agreements).\n"
                "4) Measurable KPIs & phased 90-day / 12-month implementation roadmap.\n"
                "5) Cost/trade-off and residual risk analysis.\n\n"
                "Return status='revise' if any item is missing or vague (under 180 words), "
                "or status='approve' if all 5 standards are clearly met."
            )
        )
        human = HumanMessage(
            content=(
                f"Client question:\n{state['client_question']}\n\n"
                f"Draft round: {state['revision_count']}\n\n"
                f"Analyst draft:\n{state['analysis_draft'][:4000]}"
            )
        )
        reviewer = _model().with_structured_output(CriticReview)
        review: CriticReview = reviewer.invoke([sys, human])
        return {
            "critique_suggestion": review.status,
            "critique_score": review.score,
            "critique_feedback": review.feedback.strip(),
            "history": state["history"] + [
                {
                    "agent": "Critic Agent (Advisory)",
                    "round": state["revision_count"],
                    "status": review.status,
                    "score": review.score,
                    "summary": review.feedback.strip(),
                }
            ],
        }

    def human_review_node(state: ConsultingHITLState) -> dict:
        """Human-in-the-Loop gate: pauses after Critic so a human makes the routing decision."""
        payload = interrupt(
            {
                "question": "Approve this analysis for the final report, or send it back to the Analyst?",
                "revision_count": state["revision_count"],
                "critic_score": state["critique_score"],
                "critic_suggestion": state["critique_suggestion"],
                "critic_feedback": state["critique_feedback"],
                "analysis_draft": state["analysis_draft"],
            }
        )
        if isinstance(payload, dict):
            decision = str(payload.get("decision", "revise")).strip().lower()
            notes = str(payload.get("notes", "")).strip()
        else:
            decision = str(payload).strip().lower()
            notes = ""

        normalized = "approve" if decision in ("approve", "approved", "yes", "y") else "revise"
        return {
            "human_decision": normalized,
            "human_notes": notes,
            "history": state["history"] + [
                {
                    "agent": "Human Reviewer",
                    "round": state["revision_count"],
                    "status": normalized,
                    "summary": notes or f"Decision: {normalized}",
                }
            ],
        }

    def report_node(state: ConsultingHITLState) -> dict:
        """Agent 4: Produces the final client-ready report after human approval."""
        sys = SystemMessage(
            content=(
                "You are the Report Agent at a strategy consulting firm. "
                "Format the human-approved analysis into a crisp, client-ready executive brief (under 550 words) "
                "with: Executive Summary, Major Supplier Risks Table, Recommended Mitigation Strategy, "
                "Phased Implementation Roadmap, and Key KPIs."
            )
        )
        human = HumanMessage(
            content=(
                f"Client question:\n{state['client_question']}\n\n"
                f"Approved analysis (after {state['revision_count']} analyst pass(es), "
                f"Critic score {state['critique_score']}/10):\n{state['analysis_draft'][:4500]}\n\n"
                f"Human approval notes:\n{state['human_notes'][:600] or 'Approved as written.'}"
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

    def route_after_human(state: ConsultingHITLState) -> str:
        """Human approval controls whether the workflow loops back to Analyst or proceeds to Report."""
        return "report" if state["human_decision"] == "approve" else "analyst"

    builder = StateGraph(ConsultingHITLState)
    builder.add_node("researcher", researcher_node)
    builder.add_node("analyst", analyst_node)
    builder.add_node("critic", critic_node)
    builder.add_node("human_review", human_review_node)
    builder.add_node("report", report_node)

    builder.add_edge(START, "researcher")
    builder.add_edge("researcher", "analyst")
    builder.add_edge("analyst", "critic")
    builder.add_edge("critic", "human_review")
    builder.add_conditional_edges(
        "human_review",
        route_after_human,
        {"analyst": "analyst", "report": "report"},
    )
    builder.add_edge("report", END)

    return builder.compile(checkpointer=checkpointer or InMemorySaver())


def initial_hitl_state(question: str = DEFAULT_QUESTION) -> ConsultingHITLState:
    """Create a fresh initial state for a Human-in-the-Loop consulting run."""
    return {
        "client_question": question.strip() or DEFAULT_QUESTION,
        "research_notes": "",
        "analysis_draft": "",
        "critique_feedback": "",
        "critique_suggestion": "",
        "critique_score": 0,
        "human_decision": "",
        "human_notes": "",
        "revision_count": 0,
        "history": [],
        "final_report": "",
    }

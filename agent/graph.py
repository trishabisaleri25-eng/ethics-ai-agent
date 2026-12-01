# AI Ethics Compliance Agent
# Built by Trisha J

from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import (
planner_node,
reviewer_node,
evaluator_node,
hitl_node,
reporter_node
)

def should_retry(state: AgentState) -> str:
    """
    Conditional routing logic.
    Decides whether to retry, proceed to HITL, or fallback.
    """
    quality = state["quality_score"]
    retries = state["retry_count"]
    
    if quality >= 6:
        print("✅ Quality sufficient - moving to human review")
        return "hitl"
    elif retries >= 3:
        print("⚠️  Max retries reached - escalating anyway")
        return "hitl"
    else:
        print(f"🔄 Quality too low ({quality}/10) - retrying...")
        return "retry"


def should_generate_report(state: AgentState) -> str:
    """
    Decides whether to generate report or stop
    based on human approval.
    """
    if state["human_approved"]:
        return "report"
    else:
        return "end"
    
def build_graph():
    """
    Builds and compiles the LangGraph stateful graph.
    """
    # Initialize the graph with our state
    graph = StateGraph(AgentState)
    
    # Add all nodes
    graph.add_node("planner", planner_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("evaluator", evaluator_node)
    graph.add_node("hitl", hitl_node)
    graph.add_node("reporter", reporter_node)
    
    # Set entry point
    graph.set_entry_point("planner")
    
    # Add fixed edges
    graph.add_edge("planner", "reviewer")
    graph.add_edge("reviewer", "evaluator")
    
    # Add conditional edge from evaluator
    graph.add_conditional_edges(
        "evaluator",
        should_retry,
        {
            "retry": "reviewer",
            "hitl": "hitl"
        }
    )
    
    # Add conditional edge from hitl
    graph.add_conditional_edges(
        "hitl",
        should_generate_report,
        {
            "report": "reporter",
            "end": END
        }
    )
    
    # Reporter goes to END
    graph.add_edge("reporter", END)
    
    # Compile and return
    return graph.compile()
"""
LangGraph Workflow: Reflection Loop
Orchestrates the interaction between Agent Alpha and Agent Sigma.
"""

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from operator import add

from .alpha import agent_alpha_node, OverallState
from .sigma import agent_sigma_node


def create_catalyst_workflow():
    """
    Creates the LangGraph workflow for Project Catalyst.
    
    Flow:
    1. START -> Alpha (signal processing)
    2. Alpha -> Sigma (compliance audit)
    3. Sigma -> Decision:
       - APPROVED: END
       - REJECTED: Loop back to Alpha (max 3 iterations)
       - ERROR: END
    """
    
    # Define routing logic
    def should_continue(state: OverallState) -> str:
        """Route based on Sigma's verification status"""
        status = state.get('verification_status', 'PENDING')
        current_stage = state.get('current_stage', '')
        iteration = state.get('iteration_count', 0)
        
        # Error handling
        if current_stage == 'error':
            return END
        
        # Approved by Sigma
        if status == 'APPROVED':
            return END
        
        # Rejected - check iteration limit
        if status == 'REJECTED':
            if iteration > 3:
                # Human-in-the-loop threshold exceeded
                return END
            else:
                # Loop back to Alpha with feedback
                return "alpha"
        
        # First pass or pending - continue to Sigma
        return "sigma"
    
    # Build the graph
    graph = StateGraph(OverallState)
    
    # Add nodes
    graph.add_node("alpha", agent_alpha_node)
    graph.add_node("sigma", agent_sigma_node)
    
    # Add edges
    graph.add_edge(START, "alpha")  # Always start with Alpha
    
    # Conditional routing from Sigma
    graph.add_conditional_edges(
        "sigma",
        should_continue,
        {
            "alpha": "alpha",  # Loop back
            END: END  # Approved or max iterations
        }
    )
    
    # After Alpha processes, always go to Sigma for audit
    graph.add_edge("alpha", "sigma")
    
    # Compile the graph
    app = graph.compile()
    
    return app


# For debugging: visualize the graph
def visualize_workflow():
    """Generate Mermaid diagram of the workflow (for documentation)"""
    workflow = create_catalyst_workflow()
    try:
        mermaid_code = workflow.get_graph().draw_mermaid()
        print("Workflow Mermaid Diagram:")
        print(mermaid_code)
    except Exception as e:
        print(f"Visualization requires additional dependencies: {e}")


if __name__ == "__main__":
    # Test workflow creation
    workflow = create_catalyst_workflow()
    print("✓ Catalyst workflow created successfully")
    visualize_workflow()

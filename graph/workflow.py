from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from graph.state import AgentState
from agents.clarity_agent import ClarityAgent
from agents.research_agent import ResearchAgent
from agents.validator_agent import ValidatorAgent
from agents.synthesis_agent import SynthesisAgent
from graph.routing import route_after_clarity, route_after_validation
from core.constants import (
    NODE_CLARITY, NODE_RESEARCH, NODE_VALIDATOR, NODE_SYNTHESIS
)
from core.logging import setup_logger

logger = setup_logger(__name__)

def ask_human_node(state: AgentState) -> dict:
    """Dummy node representing the interrupt."""
    logger.info("Executing ask_human_node (This should be interrupted before execution)")
    return {}

def create_workflow() -> StateGraph:
    """Compiles and returns the LangGraph workflow."""
    builder = StateGraph(AgentState)
    
    # Initialize agents
    clarity_agent = ClarityAgent()
    research_agent = ResearchAgent()
    validator_agent = ValidatorAgent()
    synthesis_agent = SynthesisAgent()
    
    # Add nodes
    builder.add_node(NODE_CLARITY, clarity_agent)
    builder.add_node("ask_human", ask_human_node)
    builder.add_node(NODE_RESEARCH, research_agent)
    builder.add_node(NODE_VALIDATOR, validator_agent)
    builder.add_node(NODE_SYNTHESIS, synthesis_agent)
    
    # Add edges
    builder.add_edge(START, NODE_CLARITY)
    
    # Conditional edge from Clarity
    builder.add_conditional_edges(
        NODE_CLARITY,
        route_after_clarity,
        {
            NODE_RESEARCH: NODE_RESEARCH,
            "ask_human": "ask_human"
        }
    )
    
    # Human loops back to Clarity
    builder.add_edge("ask_human", NODE_CLARITY)
    
    # Research -> Validator
    builder.add_edge(NODE_RESEARCH, NODE_VALIDATOR)
    
    # Conditional edge from Validator
    builder.add_conditional_edges(
        NODE_VALIDATOR,
        route_after_validation,
        {
            NODE_RESEARCH: NODE_RESEARCH,
            NODE_SYNTHESIS: NODE_SYNTHESIS
        }
    )
    
    builder.add_edge(NODE_SYNTHESIS, END)
    
    # Compile graph with checkpointing and interrupt
    memory = MemorySaver()
    graph = builder.compile(
        checkpointer=memory,
        interrupt_before=["ask_human"]
    )
    
    return graph

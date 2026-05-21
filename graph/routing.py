from graph.state import AgentState
from core.constants import (
    NODE_RESEARCH, NODE_VALIDATOR, NODE_SYNTHESIS,
    STATUS_CLEAR, STATUS_SUFFICIENT
)
from core.config import config
from core.logging import setup_logger

logger = setup_logger(__name__)

def route_after_clarity(state: AgentState) -> str:
    """Routes to Research or Interrupt based on clarity."""
    status = state.clarity_status
    if status == STATUS_CLEAR:
        logger.info("Routing -> Research Agent")
        return NODE_RESEARCH
    else:
        logger.info("Routing -> ask_human (Interrupt)")
        return "ask_human"

def route_after_research(state: AgentState) -> str:
    """Always routes Research -> Validator."""
    logger.info("Routing -> Validator Agent")
    return NODE_VALIDATOR

def route_after_validation(state: AgentState) -> str:
    """Routes to Synthesis or back to Research."""
    if state.validation_result == STATUS_SUFFICIENT:
        logger.info("Routing -> Synthesis Agent")
        return NODE_SYNTHESIS
    elif state.attempts < config.max_retries:
        logger.info(f"Routing -> Research Agent (Attempt {state.attempts + 1})")
        return NODE_RESEARCH
    else:
        logger.info("Max retries reached. Routing -> Synthesis Agent")
        return NODE_SYNTHESIS

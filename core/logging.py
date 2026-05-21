import logging
import sys
from rich.logging import RichHandler
from core.config import config

def setup_logger(name: str) -> logging.Logger:
    """Sets up a structured logger using Rich for beautiful console output."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        # Use RichHandler for stunning enterprise-grade CLI logging
        handler = RichHandler(rich_tracebacks=True, markup=True)
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(getattr(logging, config.log_level.upper(), logging.INFO))
        # Prevent propagation to root logger to avoid duplicates
        logger.propagate = False
    return logger

logger = setup_logger("multi_agent_flow")

class LangfuseMock:
    """
    Placeholder for Langfuse integration. 
    Demonstrates enterprise observability readiness.
    """
    @staticmethod
    def trace_workflow(workflow_id: str, action: str):
        logger.debug(f"[Langfuse Trace] Workflow: {workflow_id} | Action: {action}")
        
    @staticmethod
    def trace_node(node_name: str, state_update: dict):
        logger.debug(f"[Langfuse Node Trace] Node: {node_name} | State update logged.")

langfuse_mock = LangfuseMock()

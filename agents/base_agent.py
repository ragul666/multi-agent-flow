from abc import ABC, abstractmethod
from typing import Any
from graph.state import AgentState
from core.logging import setup_logger, langfuse_mock

class BaseAgent(ABC):
    """
    Base class for all agents.
    Provides common utilities for logging, observability, and state mutation.
    """
    def __init__(self, name: str):
        self.name = name
        self.logger = setup_logger(f"Agent.{name}")

    @abstractmethod
    def __call__(self, state: AgentState) -> dict:
        """
        Each agent must implement the __call__ method.
        It receives the current state and returns a dict of state updates.
        """
        pass
    
    def log_execution(self, msg: str):
        self.logger.info(f"[cyan][{self.name}][/cyan] {msg}")
        langfuse_mock.trace_node(self.name, {"msg": msg})


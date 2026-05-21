class WorkflowException(Exception):
    """Base exception for workflow errors."""
    pass

class StateValidationError(WorkflowException):
    """Raised when state validation fails."""
    pass

class AgentExecutionError(WorkflowException):
    """Raised when an agent fails to execute."""
    pass
